# UniGuide AI — Six Core Innovations & Differentiation

## Six Major Innovations

1. **Multi-Need Intelligence:** Uses a `OneVsRestClassifier` over Word + Character-WB TF-IDF features to surface overlapping student needs simultaneously rather than forcing a single brittle label.
2. **Adaptive Support Routing:** Filters the 12-department directory on eligibility and mandatory accessibility constraints before ranking by configurable weights (`0.50 × Relevance + 0.25 × Availability + 0.15 × Preference Match + 0.10 × Accessibility Match`). Zero-relevance departments are never recommended solely for shorter waiting times.
3. **Waiting-Time Bridge:** When a primary department has a long wait (e.g., ~21 days for Student Counselling), UniGuide AI preserves the student's primary referral while offering verified interim resources and alternative same-week human support (e.g., Student Welfare, Student Health nurse triage, Student Mentorship).
4. **Explainable AI:** Surfaces exact positive contributing phrases from the student's input using the fitted TF-IDF vocabulary and linear weights, displays sigmoid-calibrated probabilities, and allows direct student correction.
5. **Closed-Loop Referral Tracking:** SQLite-backed demonstration referral lifecycle (`Draft → Submitted → Accepted → Appointment Scheduled → Connected`) with private token lookup, student follow-up requests, cancellation, and protected staff status updates.
6. **Responsible AI Safeguards:** Deterministic pre-ML urgent-help detection, PII scrubbing, hashed privacy-preserving logs, explicit consent gating, uncertainty guardrails, and strict prohibition on clinical diagnosis or disciplinary scoring.

## Differentiation Against Comparable Solutions

| Dimension | Generic University FAQ Chatbot | Static Campus Support Directory | Enterprise Ticketing Portal | UniGuide AI |
| --- | --- | --- | --- | --- |
| Multi-need triage | Single intent turn | Manual browsing | Single queue form | Multi-label ML + manual toggle |
| Explainability | None | N/A | None | Contributing phrases + score breakdown |
| Long-wait mitigation | None | Static link | Silent backlog | Active Waiting-Time Bridge + interim human care |
| Consent & privacy control | Implicit | N/A | Auto-routed | Editable summary + sharing preview + explicit opt-in |
| Closed-loop visibility | Session ends after reply | None | Generic ticket ID | Token-protected visual timeline + follow-up |

*Note: This comparison summarizes architectural differences against standard campus/enterprise patterns without claiming global uniqueness.*
