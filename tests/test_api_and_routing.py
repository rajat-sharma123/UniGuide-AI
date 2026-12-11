"""Automated tests for routing, safety guardrails, and closed-loop referrals."""

from fastapi.testclient import TestClient

from backend.chat_service import generate_gemini_reply
from backend.database import init_db
from backend.main import app
from backend.routing_engine import get_all_services, recommend_departments
from backend.safety import detect_urgent_support_need

init_db()
client = TestClient(app)


def test_gemini_chat_status_does_not_expose_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert client.get("/api/chat/status").json() == {"configured": False, "model": None}

    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    response = client.get("/api/chat/status")
    assert response.status_code == 200
    assert response.json() == {"configured": True, "model": "gemini-test-model"}
    assert "test-secret" not in response.text


def test_gemini_chat_requires_explicit_consent(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")
    response = client.post(
        "/api/chat",
        json={
            "messages": [{"role": "user", "content": "I need help with fees."}],
            "consent_given": False,
        },
    )
    assert response.status_code == 400
    assert "Consent is required" in response.json()["detail"]


def test_gemini_chat_without_key_returns_setup_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.post(
        "/api/chat",
        json={
            "messages": [{"role": "user", "content": "I need help with fees."}],
            "consent_given": True,
        },
    )
    assert response.status_code == 503
    assert "Set GEMINI_API_KEY" in response.json()["detail"]


def test_gemini_chat_urgent_message_gets_human_guidance_without_model_call(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    def fail_if_called(_messages):
        raise AssertionError("Urgent messages must not be sent to Gemini.")

    monkeypatch.setattr("backend.main.generate_gemini_reply", fail_if_called)
    response = client.post(
        "/api/chat",
        json={
            "messages": [{"role": "user", "content": "I am not safe right now."}],
            "consent_given": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["urgent"]["urgent_triggered"] is True
    assert response.json()["urgent"]["options"]


def test_gemini_chat_scrubs_pii_before_model_call(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")
    observed = {}

    def capture_messages(messages):
        observed["messages"] = messages
        return "I can help you find support."

    monkeypatch.setattr("backend.main.generate_gemini_reply", capture_messages)
    response = client.post(
        "/api/chat",
        json={
            "messages": [
                {"role": "user", "content": "I need fee support. Email me at student@example.com."}
            ],
            "consent_given": True,
        },
    )
    assert response.status_code == 200
    assert observed["messages"][0]["content"].endswith("[REDACTED_EMAIL].")
    assert "student@example.com" not in observed["messages"][0]["content"]


def test_gemini_service_uses_backend_key_and_parses_reply(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    observed = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "A helpful reply."}]}}]}

    def fake_post(url, **kwargs):
        observed["url"] = url
        observed.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr("backend.chat_service.requests.post", fake_post)
    reply = generate_gemini_reply([{"role": "user", "content": "I need help."}])

    assert reply == "A helpful reply."
    assert observed["url"].endswith("/models/gemini-test-model:generateContent")
    assert observed["headers"] == {"x-goog-api-key": "test-secret"}
    assert observed["json"]["contents"][0]["parts"][0]["text"] == "I need help."


def test_health_and_services_directory():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True

    sr = client.get("/api/services")
    assert sr.status_code == 200
    s_body = sr.json()
    assert s_body["count"] == 12
    assert len(get_all_services()) == 12


def test_routing_eligibility_accessibility_and_no_irrelevant_short_wait():
    # Only request Financial Assistance — Accommodation/Community must NOT appear just for short waits
    res = recommend_departments(needs=["Financial Assistance"], preferred_channel="Video Call")
    names = [d["department_name"] for d in res["recommendations"]]
    assert "Financial Aid" in names
    assert "Career Services" not in names

    # International Student Support excluded for undergraduate domestic context
    res_ug = recommend_departments(
        needs=["Financial Assistance", "Accommodation and Housing"],
        student_type="undergraduate",
    )
    filtered_names = [f["department_name"] for f in res_ug["filtered_out"]]
    assert "International Student Support" in filtered_names

    # Waiting-Time Bridge triggers for Student Counselling (21 days wait)
    res_mh = recommend_departments(needs=["Emotional Wellbeing and Counselling"])
    counselling = next(
        d for d in res_mh["recommendations"] if d["department_name"] == "Student Counselling"
    )
    assert counselling["waiting_time_bridge"] is not None
    assert counselling["waiting_time_bridge"]["triggered"] is True
    assert counselling["waiting_time_bridge"]["retains_original_referral"] is True
    assert len(counselling["waiting_time_bridge"]["alternative_human_options"]) >= 1


def test_urgent_help_runs_independently_of_ml():
    urgent = detect_urgent_support_need("I am not safe right now and need urgent help.")
    assert urgent["urgent_triggered"] is True
    assert len(urgent["options"]) >= 2

    resp = client.post(
        "/api/analyze",
        json={"message": "I am in immediate danger and need urgent help.", "explicit_urgent_request": True},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["urgent"]["urgent_triggered"] is True
    assert len(data["urgent"]["options"]) >= 2


def test_breakup_check_in_suggests_wellbeing_and_preserves_manual_needs():
    concern = "I am struglling with my bereak up"
    response = client.post("/api/analyze", json={"message": concern})
    assert response.status_code == 200
    result = response.json()
    wellbeing = "Emotional Wellbeing and Counselling"
    assert result["predicted_categories"] == [wellbeing]
    assert result["routing_context"]

    recommendations = client.post("/api/recommend", json={"needs": [wellbeing]}).json()
    assert any(route["department_id"] == "student-counselling" for route in recommendations["recommendations"])

    manual = client.post(
        "/api/analyze",
        json={"message": concern, "manual_categories": ["Academic Support"]},
    ).json()
    assert manual["predicted_categories"] == [wellbeing, "Academic Support"]

    direct = client.post("/api/analyze", json={"message": "struggling with break up"}).json()
    assert direct["predicted_categories"] == [wellbeing]
    assert direct["routing_context"]
    assert direct["nlp_analysis"]["pipeline_order"] == "NLP -> ML"

    for ex_phrase in [
        "struggling with my ex",
        "struggling with my ex thing",
        "heartbroken and lonely after relationship ended",
    ]:
        ex_res = client.post("/api/analyze", json={"message": ex_phrase}).json()
        assert ex_res["predicted_categories"] == [wellbeing]
        assert ex_res["is_uncertain"] is False
        assert ex_res["routing_context"]

    mixed_ex = client.post(
        "/api/analyze",
        json={"message": "I am struggling with my ex and cannot focus on my exams"},
    ).json()
    assert wellbeing in mixed_ex["predicted_categories"]
    assert "Academic Support" in mixed_ex["predicted_categories"]


def test_analyze_invalid_empty_rejected():
    resp = client.post("/api/analyze", json={"message": ""})
    assert resp.status_code == 422


def test_referral_consent_and_demo_status_workflow():
    referral_payload = {
        "department_id": "student-counselling",
        "student_name": "Sam Student",
        "phone_number": "+1 555 123 4567",
        "email": "sam.student@example.test",
        "support_categories": ["Emotional Wellbeing and Counselling"],
        "referral_summary": "Seeking confidential counselling support during exam period.",
        "preferred_channel": "Video Call",
        "accessibility_needs": ["Quiet Sensory Room"],
        "consent_given": False,
    }
    no_consent = client.post("/api/referrals", json=referral_payload)
    assert no_consent.status_code == 400

    referral_payload["consent_given"] = True
    created = client.post("/api/referrals", json=referral_payload)
    assert created.status_code == 201
    referral = created.json()
    reference = referral["reference_number"]
    access_token = referral["access_token"]
    assert referral["student_name"] == "Sam Student"
    assert referral["email"] == "sam.student@example.test"
    assert referral["phone_number"] == "+1 555 123 4567"
    assert referral["default_appointment"]["date"]
    assert referral["default_appointment"]["time"]
    assert referral["default_appointment"]["venue"]
    assert referral["default_appointment"]["route_head"]
    assert referral["default_appointment"]["with_whom"]
    assert client.get(
        f"/api/referrals/{reference}",
        headers={"X-Referral-Token": "wrong"},
    ).status_code == 401
    assert client.get(
        f"/api/referrals/{reference}",
        headers={"X-Referral-Token": access_token},
    ).status_code == 200

    missing_token = client.patch(
        f"/api/referrals/{reference}/status",
        json={"status": "Accepted"},
    )
    assert missing_token.status_code == 401

    skipped_status = client.patch(
        f"/api/referrals/{reference}/status",
        json={"status": "Appointment Scheduled"},
        headers={"X-Referral-Token": access_token},
    )
    assert skipped_status.status_code == 409

    for next_status, appointment in [
        ("Accepted", None),
        ("Appointment Scheduled", "Friday 10:30 AM"),
        ("Connected", None),
    ]:
        response = client.patch(
            f"/api/referrals/{reference}/status",
            json={
                "status": next_status,
                "appointment_window": appointment,
                "actor": "Demo Support Staff",
            },
            headers={"X-Referral-Token": access_token},
        )
        assert response.status_code == 200
        assert response.json()["status"] == next_status

    refreshed = client.get(
        f"/api/referrals/{reference}",
        headers={"X-Referral-Token": access_token},
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["status"] == "Connected"
    assert refreshed.json()["appointment_window"] == "Friday 10:30 AM"
    assert refreshed.json()["appointment_count"] == 1

    headers = {"X-Referral-Token": access_token}
    status_url = f"/api/referrals/{reference}/status"
    appointment = {
        "date": "2027-01-12",
        "time": "10:30:00",
        "venue": "Student Services, Room 204",
        "route_head": "Counselling Coordinator",
    }
    assert client.patch(status_url, json={"status": "Follow-up Required"}, headers=headers).status_code == 200
    booking = {"status": "Appointment Scheduled", "appointment": appointment}
    assert client.patch(status_url, json=booking).status_code == 401
    for _ in range(2):
        booked = client.patch(status_url, json=booking, headers=headers)
        assert booked.status_code == 200
        assert booked.json()["appointment_count"] == 2

    reloaded = client.get(f"/api/referrals/{reference}", headers=headers).json()
    assert reloaded["appointment"] == appointment
    assert reloaded["appointment_count"] == 2
    assert reloaded["council_head"]
    assert reloaded["total_appointments_all_referrals"] >= 2

    with_specialist = {
        **appointment,
        "with_whom": "Dr. Kavita Iyer, Campus Counsellor",
    }
    assert client.patch(status_url, json={"status": "Follow-up Required"}, headers=headers).status_code == 200
    booked_specialist = client.patch(
        status_url,
        json={"status": "Appointment Scheduled", "appointment": with_specialist},
        headers=headers,
    )
    assert booked_specialist.status_code == 200
    assert booked_specialist.json()["appointment"]["with_whom"] == "Dr. Kavita Iyer, Campus Counsellor"
    assert booked_specialist.json()["appointment_count"] == 3


def test_model_info_endpoint_returns_real_reports():
    r = client.get("/api/model-info")
    assert r.status_code == 200
    body = r.json()
    assert body["model_metadata"]["selected_model"]
    assert body["metrics"]["test_metrics"]["macro_f1"] > 0.70
