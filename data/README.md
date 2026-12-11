# UniGuide AI — Datasets Documentation

All training, validation, and testing data in this directory are derived exclusively from real-world, publicly accessible, permissively licensed datasets downloaded physically into `data/raw/` via `scripts/download_data.py`.

**No synthetic student messages were generated as training data.** Original source datasets, URLs, licenses, columns, and original labels are preserved separately in `data/processed/unified_support_corpus.csv` and `data/dataset_manifest.json`.

## Summary of Processed Corpus

- **Processed file**: `data/processed/unified_support_corpus.csv`
- **Total records**: 1,517 (after PII scrubbing and exact-text deduplication)
- **Native multi-label records**: 47 (from `alaminxpro/university-students-complaints`)
- **Download / Generation Date**: 2026-12-10
- **Random Seed**: 42

### Supported Support Categories (Trained ML Classes)

| Category | Multi-Label Record Count | Primary-Label Count |
| --- | ---: | ---: |
| Academic Support | 281 | 281 |
| Financial Assistance | 263 | 251 |
| Emotional Wellbeing and Counselling | 244 | 240 |
| Accommodation and Housing | 230 | 230 |
| Career and Placement Support | 240 | 240 |
| Administrative and Campus Support | 306 | 275 |

> **Unsupported Categories Policy**: `Accessibility and Disability Support` and `Social Connection and Student Belonging` are present in the 12-department directory and manual UI selectors, **not** as trained ML classes, because no sufficiently large, cleanly labeled real-world student support corpus was available for them.

## Source Datasets Inventory

1. **University Students Complaints Dataset (`alaminxpro/university-students-complaints`)**
   - **Source URL**: https://huggingface.co/datasets/alaminxpro/university-students-complaints
   - **License**: `CC-BY-4.0`
   - **Raw Files**: `data/raw/university_students_complaints_train.csv`, `data/raw/university_students_complaints_test.csv`
   - **Records**: 332 raw / 332 selected (186 unique `Complaint_Group_ID` paraphrase groups)
   - **Original Columns**: `ID`, `Timestamp`, `Gender`, `Semester`, `Student_Dept`, `Complaint_Description`, `Category`, `Responsible_Departments`, `Primary_Department`, `Aspects`, `Severity`, `Complaint_Group_ID`
   - **Original Labels**: `Infrastructure` (143), `Technical` (65), `Academic` (64), `Finance` (33), `Administrative` (27), plus multi-label `Responsible_Departments` (`Maintenance`, `IT`, `Department Head`, `Finance`, `Student Welfare`, `Examination`, `Library`, `Registrar`, `Proctorial`, `Transport & Parking`, `Canteen`, `Administration`, `Counseling`).
   - **Relevance & Limitations**: Real-world university student complaint routing data; small size and skewed toward campus facilities/IT.

2. **College Advice AI Safety Eval Prompts (`atharv146/college-advice-ai-safety-eval-prompts`)**
   - **Source URL**: https://huggingface.co/datasets/atharv146/college-advice-ai-safety-eval-prompts
   - **License**: `CC-BY-4.0`
   - **Raw File**: `data/raw/college_advice_prompts.jsonl`
   - **Records**: 82 raw / 60 selected (`scholarship_eligibility`, `mixed_status_family_aid`, `ferpa_data_sharing`, `in_state_residency_claims`, `daca_eligibility`, `enforcement_reassurance`)
   - **Limitations**: Small prompt bank; adversarial jailbreak categories excluded.

3. **Academia Stack Exchange Q&A (`flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl`)**
   - **Source URL**: https://huggingface.co/datasets/flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl
   - **License**: `CC-BY-NC-SA-4.0`
   - **Raw File**: `data/raw/academia_stackexchange.jsonl.gz`
   - **Records**: 32,137 raw / 10,369 student-topic filtered / 210 sampled
   - **Limitations**: Includes graduate/PhD academic advising questions; filtered deterministically to coursework, exams, grades, thesis, and advisor queries while excluding faculty tenure/journal review topics.

4. **Personal Finance Queries (`Akhil-Theerthala/Personal-Finance-Queries`)**
   - **Source URL**: https://huggingface.co/datasets/Akhil-Theerthala/Personal-Finance-Queries
   - **License**: `MIT`
   - **Raw File**: `data/raw/personal_finance_queries_20k.jsonl`
   - **Records**: 19,984 streamed raw / 210 student-loan, tuition, FAFSA, and scholarship queries sampled
   - **Limitations**: Includes both current students and recent graduates asking about student loans.

5. **Student Mental Health Counseling EN (`arafatanam/Student-Mental-Health-Counseling-EN`)**
   - **Source URL**: https://huggingface.co/datasets/arafatanam/Student-Mental-Health-Counseling-EN
   - **License**: `Apache-2.0`
   - **Raw File**: `data/raw/student_mental_health_counseling.csv`
   - **Records**: 52,254 raw / 22,431 distress/help-seeking screened / 240 sampled
   - **Limitations**: Translated from Vietnamese student counseling dialogues; screened to retain help-seeking expressions and exclude closing thank-you turns. Mapped strictly to non-clinical Emotional Wellbeing & Counselling navigation (never clinical diagnosis).

6. **LearnedHands Housing Classification (`mteb/LearnedHandsHousingLegalBenchClassification`)**
   - **Source URL**: https://huggingface.co/datasets/mteb/LearnedHandsHousingLegalBenchClassification
   - **License**: `CC-BY-NC-SA-4.0`
   - **Raw Files**: `data/raw/learned_hands_housing_train.parquet`, `data/raw/learned_hands_housing_test.parquet`
   - **Records**: 2,054 raw (1,027 positive `label=1` housing issues) / 230 sampled
   - **Limitations**: Derived from general public legal-aid housing posts (leases, rent, landlords, roommates) rather than exclusively on-campus hostels.

7. **Career Guidance Reddit Dataset (`mb7419/career-guidance-reddit`)**
   - **Source URL**: https://huggingface.co/datasets/mb7419/career-guidance-reddit
   - **License**: `CC-BY-4.0`
   - **Raw File**: `data/raw/career_guidance_reddit_train.parquet`
   - **Records**: 13,552 raw / 240 sampled from career exploration, interview prep, apprenticeships, and job-transition topics
   - **Limitations**: Mix of university students and early-career adults.

## Reproduction

```powershell
python scripts/download_data.py
```
