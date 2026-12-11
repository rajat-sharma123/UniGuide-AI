"""UniGuide AI FastAPI Backend — Intelligent Student Triage & Routing System."""

from __future__ import annotations

import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, Optional
import requests
from dotenv import load_dotenv

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from backend.chat_service import generate_gemini_reply, gemini_is_configured, gemini_model_name
from backend.database import get_db, init_db
from backend.referral_service import (
    create_referral,
    get_referral_by_identifier,
    request_follow_up,
    update_referral_status,
    cancel_referral,
)
from backend.routing_engine import get_all_services, recommend_departments
from backend.safety import (
    RESPONSIBLE_AI_NOTICE,
    detect_urgent_support_need,
    safe_log_digest,
    sanitize_pii,
)
from backend.schemas import (
    AnalyzeRequest,
    ChatRequest,
    HealthResponse,
    RecommendRequest,
    ReferralCancelRequest,
    ReferralCreateRequest,
    ReferralFollowUpRequest,
    ReferralStatusUpdateRequest,
)
from ml.predict import ALL_DIRECTORY_CATEGORIES, load_model_bundle, load_model_metadata, predict_support_needs

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT_DIR / "reports"
MANIFEST_PATH = ROOT_DIR / "data" / "dataset_manifest.json"
load_dotenv(ROOT_DIR / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("uniguide.api")

init_db()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    try:
        load_model_bundle()
        logger.info("Trained Scikit-learn model loaded successfully.")
    except Exception as exc:
        logger.warning("Model bundle not loaded at startup: %s", exc)
    yield


app = FastAPI(
    title="UniGuide AI API",
    description=(
        "Intelligent Student Triage & Routing System for the ServiceNow Co-Innovation Hackathon. "
        "Support-navigation prototype — not a medical diagnostic or clinical risk-scoring tool."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins_env = os.environ.get(
    "UNIGUIDE_CORS_ORIGINS",
    os.environ.get(
        "SAHAROUTE_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    ),
)
allowed_origins = [o.strip() for o in cors_origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if REPORTS_DIR.exists():
    app.mount("/reports", StaticFiles(directory=str(REPORTS_DIR)), name="reports")


@app.get("/api/chat/status", tags=["Gemini Chat"])
def chat_status() -> Dict[str, Any]:
    return {
        "configured": gemini_is_configured(),
        "model": gemini_model_name() if gemini_is_configured() else None,
    }


@app.post("/api/chat", tags=["Gemini Chat"])
def chat_with_gemini(req: ChatRequest) -> Dict[str, Any]:
    if not req.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Consent is required before sending messages to Google Gemini.",
        )

    messages = [
        {"role": turn.role, "content": sanitize_pii(turn.content)}
        for turn in req.messages
    ]
    latest_user_message = next(
        (message["content"] for message in reversed(messages) if message["role"] == "user"),
        "",
    )
    urgent = detect_urgent_support_need(latest_user_message)
    if urgent["urgent_triggered"]:
        return {
            "reply": urgent["guidance"],
            "urgent": urgent,
        }

    if not gemini_is_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini chat is not configured. Set GEMINI_API_KEY on the backend, or use the standard check-in.",
        )

    try:
        reply = generate_gemini_reply(messages)
    except requests.Timeout as exc:
        logger.warning("Gemini chat request timed out.")
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Gemini did not respond in time. Please try again.",
        ) from exc
    except requests.RequestException as exc:
        logger.warning("Gemini chat request failed.")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini is temporarily unavailable. Please try again or use the standard check-in.",
        ) from exc
    except ValueError as exc:
        logger.warning("Gemini returned an invalid chat response.")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini returned an unusable response. Please try again.",
        ) from exc

    return {"reply": reply, "urgent": urgent}


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    model_loaded = False
    try:
        load_model_bundle()
        model_loaded = True
    except Exception:
        model_loaded = False
    return HealthResponse(
        status="ok",
        service="UniGuide AI",
        model_loaded=model_loaded,
        database_ready=True,
        responsible_ai_notice=RESPONSIBLE_AI_NOTICE,
    )


@app.get("/api/services", tags=["Directory"])
def list_services() -> Dict[str, Any]:
    services = get_all_services()
    return {
        "count": len(services),
        "is_demonstration": True,
        "categories": ALL_DIRECTORY_CATEGORIES,
        "services": services,
    }


@app.post("/api/analyze", tags=["ML Triage"])
def analyze_student_concern(req: AnalyzeRequest) -> Dict[str, Any]:
    # Never log raw student message text (Responsible AI privacy safeguard)
    logger.info("POST /api/analyze payload=%s", safe_log_digest(req.message))

    # Urgent-help detection runs FIRST and INDEPENDENTLY of ML classification
    urgent = detect_urgent_support_need(req.message, explicit_urgent_request=req.explicit_urgent_request)

    try:
        ml_result = predict_support_needs(req.message, manual_categories=req.manual_categories)
    except Exception as exc:
        logger.error("ML prediction failed: %s", exc)
        if urgent["urgent_triggered"]:
            # Never block urgent human support if ML fails
            return {
                "urgent": urgent,
                "predicted_categories": req.manual_categories,
                "model_predicted_categories": [],
                "category_probabilities": {},
                "is_calibrated": False,
                "is_uncertain": True,
                "uncertainty_reason": "Automated classification unavailable; immediate human support options displayed.",
                "clarification_prompt": None,
                "contributing_phrases": [],
                "category_explanations": [],
                "available_categories": ALL_DIRECTORY_CATEGORIES,
                "responsible_ai_notice": RESPONSIBLE_AI_NOTICE,
            }
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Classification model is currently unavailable.",
        )

    return {
        "urgent": urgent,
        **ml_result,
        "available_categories": ALL_DIRECTORY_CATEGORIES,
        "responsible_ai_notice": RESPONSIBLE_AI_NOTICE,
    }


@app.post("/api/recommend", tags=["Routing Engine"])
def recommend_services(req: RecommendRequest) -> Dict[str, Any]:
    routing = recommend_departments(
        needs=req.needs,
        need_weights=req.category_probabilities,
        student_type=req.student_type,
        preferred_channel=req.preferred_channel,
        accessibility_requirements=req.accessibility_requirements,
        mandatory_accessibility=req.mandatory_accessibility,
        routing_weights=req.routing_weights,
        top_k=req.top_k,
    )
    return {
        **routing,
        "responsible_ai_notice": RESPONSIBLE_AI_NOTICE,
    }


@app.post("/api/referrals", status_code=status.HTTP_201_CREATED, tags=["Referrals"])
def create_demo_referral(
    req: ReferralCreateRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    logger.info("POST /api/referrals dept=%s consent=%s", req.department_id, req.consent_given)
    return create_referral(db, req)


@app.get("/api/referrals/{identifier}", tags=["Referrals"])
def get_demo_referral(
    identifier: str,
    token: Optional[str] = Query(default=None),
    x_referral_token: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    resolved_token = x_referral_token or token
    return get_referral_by_identifier(db, identifier, resolved_token)


@app.patch("/api/referrals/{identifier}/status", tags=["Referrals"])
def patch_referral_status(
    identifier: str,
    req: ReferralStatusUpdateRequest,
    token: Optional[str] = Query(default=None),
    x_referral_token: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    resolved_token = x_referral_token or token
    return update_referral_status(
        db=db,
        identifier=identifier,
        new_status=req.status,
        note=req.note,
        appointment_window=req.appointment_window,
        appointment=req.appointment,
        token=resolved_token,
        actor=req.actor,
    )


@app.post("/api/referrals/{identifier}/cancel", tags=["Referrals"])
def cancel_demo_referral(
    identifier: str,
    req: ReferralCancelRequest,
    token: Optional[str] = Query(default=None),
    x_referral_token: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    resolved_token = x_referral_token or token
    return cancel_referral(db, identifier, resolved_token, req.reason)


@app.post("/api/referrals/{identifier}/follow-up", tags=["Referrals"])
def followup_demo_referral(
    identifier: str,
    req: ReferralFollowUpRequest,
    token: Optional[str] = Query(default=None),
    x_referral_token: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    resolved_token = x_referral_token or token
    return request_follow_up(db, identifier, resolved_token, req.note)


@app.get("/api/model-info", tags=["Technical Demonstration"])
def get_model_info() -> Dict[str, Any]:
    metadata = load_model_metadata()
    metrics_path = REPORTS_DIR / "metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    error_analysis_path = REPORTS_DIR / "error_analysis.md"
    error_analysis = error_analysis_path.read_text(encoding="utf-8") if error_analysis_path.exists() else ""

    return {
        "model_metadata": metadata,
        "metrics": metrics,
        "dataset_manifest": manifest,
        "error_analysis_excerpt": error_analysis[:2500],
        "report_assets": {
            "confusion_matrix": "/reports/confusion_matrix.png",
            "class_distribution": "/reports/class_distribution.png",
            "model_comparison": "/reports/model_comparison.png",
            "text_length_distribution": "/reports/text_length_distribution.png",
        },
        "responsible_ai_notice": RESPONSIBLE_AI_NOTICE,
    }
