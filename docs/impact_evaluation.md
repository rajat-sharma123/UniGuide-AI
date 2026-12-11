# UniGuide AI — Impact Evaluation & Journey Comparison

## Evaluation Scope & Honesty Statement
UniGuide AI separates **actual measured prototype results**, **simulated referral workflow outcomes**, and **projected institutional benefits**. No fabricated reductions in real university wait times or clinical wellbeing outcomes are claimed.

## 1. Conventional Student Journey vs. UniGuide AI Journey

| Evaluation Criterion | Conventional University Search (Baseline Scenario) | UniGuide AI Prototype Journey | Evidence Basis |
| --- | --- | --- | --- |
| Departments to inspect | 12 separate department pages | 1 unified check-in + ranked shortlist | Architecture (12-dept directory) |
| Steps to identify support | Manual browsing & trial-and-error calls/emails | 3 guided steps (Check-in → Review → Pathway) | Implemented UI flow |
| Unnecessary redirects | High when concerns overlap (e.g., fees + exams) | Mitigated by multi-label ML + manual confirmation | `OneVsRestClassifier` + UI toggles |
| 3-week counselling wait | Student waits without structured interim plan | Waiting-Time Bridge activates automatically (>7 days) | Implemented in `routing_engine.py` |
| Referral visibility | Opaque email/ticket with repeated storytelling | Closed-loop `SR-...` tracker + follow-up + cancel | Implemented in SQLite + FastAPI |

## 2. Actual Measured Prototype Metrics
- **Held-out ML Triage Accuracy (Top-1):** `93.95%` across 6 real-world support categories (`test.csv`, n=215).
- **Held-out Multi-Label Macro F1:** `0.9017` (Recall `0.9461`, Hamming Loss `0.0380`).
- **Triage Inference Latency:** Sub-50ms local CPU inference using pre-loaded `models/best_model.joblib`.
- **Automated Verification:** Verified via `pytest` unit/integration tests and live Chromium browser end-to-end tests across desktop, tablet, and mobile viewports.

## 3. Simulated Outcomes (Prototype Demonstration)
- Consent-gated referral creation (`SR-...`), private token lookup, follow-up escalation (`Follow-up Required`), cancellation, and coordinator lifecycle transitions (`Submitted → Accepted → Appointment Scheduled → Connected`) executed deterministically against local SQLite storage.

## 4. Projected Benefits (Hypothesized Upon Campus Pilot)
- Reduced duplicate intake transfers when students present multi-department needs.
- Earlier student engagement with interim human check-ins (`Student Welfare` / `Student Mentorship`) during peak-semester waiting lists — subject to formal campus pilot validation.
