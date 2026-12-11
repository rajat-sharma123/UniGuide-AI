# UniGuide AI — ML Methodology & Experimental Results

## ML Training Pipeline

```mermaid
flowchart LR
    RAW[7 Public Open-Licensed Corpora<br/>data/raw/] --> CUR[Deterministic Cleaning & Mapping<br/>scripts/download_data.py]
    CUR --> PREP[PII Scrubbing, Negation Preservation<br/>& Deduplication - ml/preprocess.py]
    PREP --> SPLIT[StratifiedGroupKFold Split<br/>Train 1076 / Val 215 / Test 215]
    SPLIT --> FEAT[FeatureUnion: Word 1-2g + Char-WB 3-5g<br/>Fitted Strictly on Train]
    FEAT --> CV[5-Fold GridSearchCV<br/>5 Candidate Algorithms]
    CV --> SEL[Select Best by Val Macro F1<br/>& Tune Multi-Label Threshold]
    SEL --> EVAL[Untouched Held-Out Test Evaluation<br/>reports/metrics.json]
```

## Leakage-Safe Splitting
- `ml/preprocess.py` removes emails, phone numbers, and IDs, normalizes contractions and UK/US spelling variants (`counsellor -> counselor`), preserves negations (`not`, `cannot`, `never`, `unable`), and deduplicates normalized text.
- Using `StratifiedGroupKFold(n_splits=7)` over `group_id` guarantees paraphrase groups (`Complaint_Group_ID` in `alaminxpro/university-students-complaints`) never span across `train.csv` (1,076 rows), `val.csv` (215 rows), and `test.csv` (215 rows).

## Validation Model Comparison

| Model | CV Train Macro F1 | Optimal Threshold | Val Macro F1 | Val Top-1 Accuracy | Val Hamming Loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Logistic Regression (Balanced)** | **0.9314** | **0.40** | **0.9078** | **0.9302** | **0.0349** |
| Linear SVM (Calibrated) | 0.9217 | 0.35 | 0.9061 | 0.9395 | 0.0341 |
| Random Forest (Balanced) | 0.9120 | 0.45 | 0.8842 | 0.9302 | 0.0419 |
| Multinomial Naive Bayes | 0.9111 | 0.60 | 0.8837 | 0.8884 | 0.0403 |
| Baseline (Dummy Stratified) | 0.1668 | 0.35 | 0.1707 | 0.1860 | 0.2775 |

## Selection Justification
**Logistic Regression (Balanced)** inside `OneVsRestClassifier` achieved the highest 5-fold CV Macro F1 (`0.9314`) and highest Validation Macro F1 (`0.9078`) at threshold `0.40`, while providing native log-odds calibrated probabilities and direct `.coef_` weights for word-level Explainable AI without calibration wrapper overhead.

## Untouched Held-Out Test Performance (215 records)
- **Top-1 Primary Accuracy:** `0.9395` (93.95%)
- **Multi-Label Macro F1:** `0.9017`
- **Multi-Label Micro F1:** `0.8964`
- **Multi-Label Weighted F1:** `0.8974`
- **Multi-Label Macro Precision / Recall:** `0.8627` / `0.9461`
- **Exact-Match Accuracy:** `0.7953`
- **Hamming Loss:** `0.0380`
