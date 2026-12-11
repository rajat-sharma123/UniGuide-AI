# UniGuide AI — End-to-End Student Journey

```mermaid
flowchart LR
    A[Landing Page<br/>The Right Support Starts Here] --> B[Student Check-in<br/>Concern + Preferences + Accessibility]
    B --> C{Urgent Safety<br/>Signal?}
    C -- Yes --> U[Immediate Human &<br/>Emergency Support Modal]
    C -- No / Parallel --> D[ML Analysis & Explainable AI<br/>Review & Correct Categories]
    D --> E[Adaptive Support Pathway<br/>12-Dept Routing + Waiting-Time Bridge]
    E --> F[Referral & Explicit Consent<br/>Edit Summary & Sharing Preview]
    F -- Consent Given --> G[Closed-Loop Referral Tracking<br/>Submitted to Connected]
    F -- Consent Declined --> H[Explore Resources Privately<br/>No Data Submitted]
```

## Journey Stages

1. **Landing Page:** Clear value proposition, supported domains, privacy commitments, and one-click access to Urgent Help.
2. **Student Check-in:** Guided natural-language box with optional demo prompts, preferred communication channel, student context, accessibility needs, and manual category overrides.
3. **Intelligent Analysis:** Displays calibrated ML probabilities, contributing words/phrases from the student's message, uncertainty clarification when needed, and full student editability.
4. **Personalized Support Pathway:** Filters ineligible departments, ranks eligible matches, explains each score, and activates the Waiting-Time Bridge when estimated waits exceed 7 days.
5. **Referral & Consent:** Shows exact shared fields, lets the student edit their summary, and requires an explicit consent checkbox before persistence.
6. **Referral Tracking:** Provides a unique `SR-...` reference number, private access token, visual lifecycle bar, activity log, follow-up button, and cancellation button.
