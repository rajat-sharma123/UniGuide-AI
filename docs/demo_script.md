# UniGuide AI — Demonstration Scenarios & Live Demo Script

*Note: All scenarios below are clearly labelled fictional software test cases. ML outputs are live predictions from the trained Scikit-learn model, never hardcoded.*

## 8 Verification Scenarios

- **Scenario A (Multi-need Academic & Financial):** `"I am struggling to pay my university fees and cannot concentrate on my examinations."` — Showcases financial signal detection, explainable phrases, and manual/multi-need confirmation alongside Academic Support.
- **Scenario B (Counselling Support & Waiting-Time Bridge):** `"I would like to speak with a university counsellor."` — Demonstrates student correction/confirmation to `Emotional Wellbeing and Counselling`, routing to `Student Counselling` (~21-day wait), and activation of the **Waiting-Time Bridge** with interim resources and same-week `Student Welfare` human check-in.
- **Scenario C (Accommodation Support):** `"I am facing problems with my hostel accommodation."` — Tests real model output (and documents domain vocabulary differences between US rental posts and campus hostel terminology honestly), allowing student selection of `Accommodation and Housing` to route to `Accommodation Services`.
- **Scenario D (Career Support):** `"I am confused about internships and career opportunities."` — Cleanly classifies `Career and Placement Support` with contributing phrases (`"career"`, `"opportunities"`, `"internship"`) and routes to `Career Services`.
- **Scenario E (Uncertain Input):** `"I do not know what to do."` — Triggers UniGuide AI's uncertainty guardrail (`is_uncertain=True`), asks a gentle clarification question, and offers human `Student Welfare` navigation instead of forcing a brittle prediction.
- **Scenario F (Consent Declined):** On the Referral & Consent page, clicking **Explore Without Consenting** keeps zero data in SQLite while respecting the student's right to browse interim resources.
- **Scenario G (Unresolved Referral & Follow-up):** After submitting a consented demonstration referral (`SR-...`), open Referral Tracking, click **Request Follow-up**, and verify status transitions to `Follow-up Required` with a timestamped timeline event; optionally use the protected Demo Staff Status Simulator to advance to `Accepted → Appointment Scheduled → Connected`.
- **Scenario H (Urgent Human Assistance):** Clicking **Urgent Help** in the top navigation bar — or typing an urgent safety phrase — immediately displays verified local emergency guidance and campus walk-in support options independently of ML classification.
