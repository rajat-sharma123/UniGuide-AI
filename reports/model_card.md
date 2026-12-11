# UniGuide AI — Model Card

## Model Overview
- **Model Type**: `Logistic Regression (Balanced)` inside a Scikit-learn TF-IDF + `OneVsRestClassifier` pipeline
- **Training Records**: 1076 | **Validation**: 215 | **Held-Out Test**: 215
- **TF-IDF Vocabulary Size**: 15,596 features
- **Multi-label Decision Threshold**: 0.4

## Intended Use
Designed strictly for non-clinical student support-navigation and university department triage across 6 trained categories: Academic Support, Financial Assistance, Emotional Wellbeing and Counselling, Accommodation and Housing, Career and Placement Support, Administrative and Campus Support.

## Out-of-Scope & Prohibited Uses
- **Not a medical or mental health diagnostic tool**.
- **Does not compute clinical risk scores** or predict self-harm severity.
- **Never used for automated disciplinary or academic-penalty decisions**.
- Categories without sufficient real training corpora (`Accessibility and Disability Support`, `Social Connection and Student Belonging`) are handled via explicit student selection and directory rules rather than trained ML predictions.

## Held-Out Test Performance (Untouched Split)

| Metric | Score |
| --- | ---: |
| Multi-label Macro F1 | 0.9017 |
| Multi-label Micro F1 | 0.8964 |
| Multi-label Weighted F1 | 0.8974 |
| Top-1 Primary Category Accuracy | 0.9395 |
| Exact-Match Accuracy | 0.7953 |
| Hamming Loss | 0.0380 |

## Per-Category Test Performance

| Category | Precision | Recall | F1 | Test Support |
| --- | ---: | ---: | ---: | ---: |
| Academic Support | 0.8261 | 0.9500 | 0.8837 | 40 |
| Financial Assistance | 0.7778 | 0.8974 | 0.8333 | 39 |
| Emotional Wellbeing and Counselling | 0.9444 | 1.0000 | 0.9714 | 34 |
| Accommodation and Housing | 0.9697 | 0.9697 | 0.9697 | 33 |
| Career and Placement Support | 0.8250 | 0.9706 | 0.8919 | 34 |
| Administrative and Campus Support | 0.8333 | 0.8889 | 0.8602 | 45 |

## Key Limitations
1. **Composite Corpus Domain Shift**: Real university complaints (`alaminxpro/university-students-complaints`, 332 rows) are augmented with real public domain-specific help-seeking corpora (Academia Stack Exchange, Personal Finance student-loan queries, Student Mental Health Counseling EN, LearnedHands Housing, Career Guidance Reddit). Differences in register (short campus complaints vs. longer online help posts) can influence probability calibration.
2. **Limited Native Multi-Label Co-occurrence**: Only 47 records in the processed corpus carry multiple simultaneous ground-truth labels; multi-need predictions rely primarily on independent One-vs-Rest decision boundaries.
3. **English-Only**: Trained exclusively on English text.
4. **Total Source Datasets**: 7 verified open-licensed datasets documented in `data/README.md`.