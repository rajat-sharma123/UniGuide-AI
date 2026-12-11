# UniGuide AI — System Architecture

```mermaid
flowchart TB
    subgraph Frontend["React + Vite + Tailwind CSS Frontend (Port 5173)"]
        UI1[Landing & Check-in]
        UI2[Explainable Analysis & Pathway]
        UI3[Consent & Referral Tracker]
        UI4[Judge Technical Demo]
    end

    subgraph Backend["FastAPI Backend (Port 8000)"]
        API[REST Endpoints & Pydantic Schemas]
        SAFE[Responsible AI Safety & PII Scrubber]
        ML[Scikit-learn Pipeline<br/>models/best_model.joblib]
        ROUTE[Adaptive Routing Engine<br/>& Waiting-Time Bridge]
        REF[Referral Lifecycle Service]
    end

    subgraph Storage["Local Persistence & Artifacts"]
        DB[(SQLite DB<br/>backend/saharoute.db)]
        DATA[(Real-World Corpora<br/>data/raw & data/processed)]
        REP[(Evaluation Reports & Charts<br/>reports/)]
    end

    UI1 --> API
    UI2 --> API
    UI3 --> API
    UI4 --> API
    API --> SAFE
    SAFE --> ML
    API --> ROUTE
    API --> REF
    REF --> DB
    DATA --> ML
    ML --> REP
```

## Referral Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: Explicit Student Consent
    Submitted --> Accepted: Staff Coordinator Accepts
    Accepted --> AppointmentScheduled: Slot Assigned
    AppointmentScheduled --> Connected: Human Support Connected
    Submitted --> FollowUpRequired: Student Follow-up
    Accepted --> FollowUpRequired: Student Follow-up
    AppointmentScheduled --> FollowUpRequired: Student Follow-up
    Connected --> FollowUpRequired: Student Follow-up
    FollowUpRequired --> Accepted
    FollowUpRequired --> AppointmentScheduled
    FollowUpRequired --> Connected
    Submitted --> Cancelled: Student Cancels
    Accepted --> Cancelled: Student Cancels
    AppointmentScheduled --> Cancelled: Student Cancels
    Submitted --> Declined: Department Redirects
```
