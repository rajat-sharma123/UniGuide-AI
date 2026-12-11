# UniGuide AI — Intelligent Student Triage & Routing System

> **Every Student. The Right Support. The Right Time.**
> *Finding help is not the outcome. Receiving help is.*

Built for the **ServiceNow Co-Innovation Hackathon — Track 01: Student Triage & Routing**.

## Key Capabilities

1. **Multi-Need Intelligence:** Trained Scikit-learn `OneVsRestClassifier(LogisticRegression)` over a Word + Character-WB TF-IDF `FeatureUnion` trained on **1,506** real-world, open-licensed records across 6 student support categories (`93.95%` held-out test Top-1 accuracy, `0.9017` Macro F1).
2. **Adaptive Support Routing:** Ranks 12 demonstration university departments using eligibility filters, mandatory accessibility constraints, and configurable weights (`0.50 Relevance + 0.25 Availability + 0.15 Preference + 0.10 Accessibility`).
3. **Waiting-Time Bridge:** Automatically activates interim resources and alternative same-week human support options when an estimated wait exceeds 7 days (e.g. ~21-day Student Counselling intake) while retaining the primary referral.
4. **Explainable AI:** Displays sigmoid-calibrated likelihoods, positive contributing words/phrases from the student's text, and interactive category correction.
5. **Gemini Support Chat:** Optional, consent-gated conversational check-in powered by the Google Gemini API. Chat messages are PII-scrubbed before they are sent to Google; the API key remains on the backend. A standard manual check-in remains available.
6. **Triage Flowchart:** After sharing a concern, students see the analysis, review, service-routing, and referral-consent steps, with urgent human support highlighted separately.
7. **Closed-Loop Referral Tracking:** Consent-based referrals collect name, phone, and email; students can track with a private access token, request follow-up, or cancel. A demo status simulator advances through valid support-desk steps without notifying a real university.
8. **Responsible AI & Privacy:** Deterministic pre-ML urgent-help detection, concern-text PII scrubbing, privacy-preserving hashed logging, uncertainty guardrails, and zero clinical diagnoses or risk scoring. Referral contact data is stored only after explicit consent.

## Project Structure

```text
UniGuide-AI/
├── data/               # Real-world raw & processed corpora + dataset_manifest.json + README.md
├── notebooks/          # model_training.ipynb for hackathon judges
├── scripts/            # download_data.py & build_notebook.py
├── ml/                 # preprocess.py, train.py, evaluate.py, predict.py, explain.py
├── models/             # best_model.joblib & model_metadata.json
├── backend/            # FastAPI app, SQLite/SQLAlchemy models, routing engine, safety guards
├── frontend/           # React + Vite + Tailwind CSS + Lucide + Framer Motion + Recharts
├── reports/            # Generated EDA charts, confusion matrix, metrics.json, model_card.md
├── screenshots/        # Browser E2E verification captures
├── tests/              # Pytest ML, routing, safety & API integration suite
├── docs/               # Problem, persona, journey, architecture, methodology & demo docs
└── start.ps1           # Windows PowerShell launcher
```

## Installation & Startup (Windows)

```powershell
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. (Optional) Re-download datasets & retrain model
python scripts/download_data.py
python -m ml.preprocess
python -m ml.train
python -m ml.evaluate

# 3. Install Frontend dependencies
cd frontend
npm install
cd ..

# 4. Run Automated Tests
pytest -v

# 5. Launch Full-Stack App (Backend :8000 + Frontend :5173)
.\start.ps1
```

Open `http://127.0.0.1:5173` in your browser (API docs at `http://127.0.0.1:8000/docs`).

## Gemini Chat Setup

The chatbot is optional. To enable it, copy `.env.example` to `.env`, then add your Google AI Studio API key to `GEMINI_API_KEY`:

```powershell
Copy-Item .env.example .env
# Edit .env and set GEMINI_API_KEY=your-key
```

Restart the backend after changing `.env`. The default model is `gemini-3.5-flash-lite`; set `GEMINI_MODEL` in `.env` to use another model available to your API key. Keep `.env` private and never put the key in frontend code. The key is read only by the backend and `.env` is git-ignored.

Students must opt in before a chat message is sent. Obvious emails, phone numbers, and student IDs are scrubbed before forwarding messages to Google Gemini. The app does not persist chat transcripts, but the student's messages are processed by Google to generate replies; avoid sharing information they do not want sent to that service. The manual check-in works without Gemini configured.

## Referral Demonstration

No student or staff login is required for this demonstration. When creating a referral, enter the contact details you want associated with it and review the consent notice. Keep the generated reference number and private access token; they are required to look up and manage that referral. The token also authorizes the demo status simulator for that referral.

The status simulator is for demonstration only. Referral records and status changes remain in the local SQLite database; they are not sent to real university staff or external systems.
