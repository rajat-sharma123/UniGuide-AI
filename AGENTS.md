# AGENTS.md — SahaRoute AI Workspace Guide

## Project Overview
SahaRoute AI is an Intelligent Student Triage & Routing System built for the ServiceNow Co-Innovation Hackathon (Track 01).

## Key Directories
- `data/raw/` & `data/processed/`: Real-world open-licensed datasets downloaded via `scripts/download_data.py` and split via `ml/preprocess.py`.
- `ml/`: Preprocessing, training, evaluation, prediction, and explainability modules.
- `models/`: Persisted Scikit-learn `best_model.joblib` and `model_metadata.json`.
- `reports/`: Generated EDA charts, model comparison CSV, metrics JSON, error analysis, and model card.
- `backend/`: FastAPI server, SQLite/SQLAlchemy referral persistence, adaptive routing engine, and safety/privacy guards.
- `frontend/`: React + Vite + Tailwind CSS application.
- `tests/`: Automated pytest suite covering ML integrity, routing, safety, referrals, and API contracts.

## Integrity Rules
- Never fabricate dataset metrics, record counts, or hardcoded ML scenario outputs.
- Never log raw student concern messages or bypass explicit consent / token checks.
- Always run `pytest` after backend or ML changes and `npm run build` after frontend changes.
