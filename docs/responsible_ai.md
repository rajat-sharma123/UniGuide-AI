# UniGuide AI — Responsible AI & Privacy Framework

## Core Commitments

UniGuide AI is a **student support-navigation prototype** — **not** a medical diagnostic system, crisis intervention authority, or disciplinary tool.

## Implemented Safeguards

1. **No Clinical Diagnosis or Risk Scoring:** The system classifies support-routing domains (Academic, Financial, Counselling Navigation, Housing, Career, Administration) and never predicts clinical diagnoses or severity scores.
2. **Urgent Help Independence:** `backend/safety.py` runs `detect_urgent_support_need` deterministically *before* and *independently of* ML inference. An "Urgent Help" button is also permanently accessible in the navigation bar, Landing page, Check-in page, and Analysis page. No fake emergency phone numbers are fabricated.
3. **Minimum Necessary Data & PII Scrubbing:** Emails, phone numbers, and student ID strings are masked before storage or inference via `sanitize_pii`.
4. **Privacy-Preserving Logging:** Backend logs record only non-reversible SHA-256 hash prefixes and character counts (`safe_log_digest`), never raw student text.
5. **Explicit Informed Consent:** `POST /api/referrals` enforces `consent_given=True` (HTTP 400 otherwise). Students can edit their summary, preview every shared field, and explore recommendations without submitting anything.
6. **Token-Protected Referral Access & Protected Staff Actions:** Reading, cancelling, or requesting follow-up on a referral requires the private `access_token` (`X-Referral-Token`), and department status transitions require `X-Staff-Key`.
7. **Uncertainty Handling & Human Review:** Short, ambiguous, or low-coverage inputs trigger `is_uncertain=True` with clarification prompts and direct human-welfare routing instead of overconfident guesses.
8. **No Unsupported ML Claims:** `Accessibility and Disability Support` and `Social Connection and Student Belonging` are offered as explicit manual selections rather than pretending the ML classifier was trained on them.
