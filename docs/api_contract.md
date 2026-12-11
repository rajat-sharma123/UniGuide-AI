# UniGuide AI — FastAPI REST API Contract

Base URL (local development): `http://127.0.0.1:8000`
Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`

## Endpoints

### 1. `GET /health`
Returns backend health, whether `models/best_model.joblib` loaded, SQLite readiness, and the Responsible AI notice.

### 2. `GET /api/services`
Returns all 12 clearly labelled demonstration university support departments and supported categories.

### 3. `POST /api/analyze`
- **Body:** `{ "message": string, "manual_categories": string[], "explicit_urgent_request": boolean }`
- **Behavior:** Runs `detect_urgent_support_need` independently of ML, scrubs PII, runs `predict_support_needs`, returns `urgent`, `predicted_categories`, `category_probabilities`, `is_calibrated`, `is_uncertain`, `contributing_phrases`, and `category_explanations`.

### 4. `POST /api/recommend`
- **Body:** `{ "needs": string[], "category_probabilities": object?, "student_type": string, "preferred_channel": string, "accessibility_requirements": string[], "mandatory_accessibility": boolean, "routing_weights": object?, "top_k": int }`
- **Behavior:** Filters departments on eligibility & mandatory accessibility, ranks with `0.50*Relevance + 0.25*Availability + 0.15*Preference + 0.10*Accessibility`, and attaches `waiting_time_bridge` when `estimated_waiting_days > 7`.

### 5. `POST /api/referrals`
- **Body:** `{ "department_id": string, "support_categories": string[], "referral_summary": string, "shared_fields": string[], "preferred_channel": string, "accessibility_needs": string[], "consent_given": boolean }`
- **Validation:** Returns HTTP `400` if `consent_given` is `false`. Returns HTTP `201` with `reference_number` (`SR-...`) and private `access_token`.

### 6. `GET /api/referrals/{id}`
- **Auth:** `X-Referral-Token` header or `token` query parameter (HTTP `401` if missing/invalid).
- **Behavior:** Accepts UUID `id` or `reference_number`.

### 7. `PATCH /api/referrals/{id}/status`
- **Auth:** `X-Staff-Key` header (HTTP `403` if invalid).
- **Body:** `{ "status": string, "note": string?, "appointment_window": string?, "actor": string }`
- **Behavior:** Enforces `ALLOWED_TRANSITIONS` (`409` on invalid transition).

### 8. `POST /api/referrals/{id}/follow-up`
- **Auth:** `X-Referral-Token` header or `token` query parameter.
- **Body:** `{ "note": string }` -> transitions to `Follow-up Required` and appends timeline event.

### 9. `POST /api/referrals/{id}/cancel`
- **Auth:** `X-Referral-Token` header or `token` query parameter.
- **Body:** `{ "reason": string }` -> transitions to `Cancelled`.

### 10. `GET /api/model-info`
Returns persisted `models/model_metadata.json`, `reports/metrics.json`, `data/dataset_manifest.json`, error analysis excerpt, and report chart URLs under `/reports/`.
