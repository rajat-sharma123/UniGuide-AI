"""Train, tune, compare, and persist Scikit-learn multi-label classifiers for UniGuide AI.

Model selection and threshold tuning are performed strictly on training cross-validation
and the validation split (data/processed/val.csv). The held-out test split (test.csv)
is never accessed during training or model selection.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    hamming_loss,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.svm import LinearSVC

from ml.preprocess import (
    NEGATION_PRESERVING_STOP_WORDS,
    PROCESSED_DIR,
    RANDOM_SEED,
    SUPPORTED_CATEGORIES,
    parse_labels,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"


def binarize_labels(df: pd.DataFrame, mlb: MultiLabelBinarizer) -> np.ndarray:
    label_lists = df["labels"].map(parse_labels).tolist()
    return mlb.transform(label_lists)


def compute_multilabel_metrics(
    y_true: np.ndarray,
    y_probs: np.ndarray,
    threshold: float,
    primary_true: List[str],
    classes: List[str],
) -> Dict[str, float]:
    y_pred = (y_probs >= threshold).astype(int)
    # Primary top-1 label metric for intuitive triage comparison
    top_idx = np.argmax(y_probs, axis=1)
    primary_pred = [classes[i] for i in top_idx]

    return {
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "micro_f1": float(f1_score(y_true, y_pred, average="micro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "exact_match_accuracy": float(accuracy_score(y_true, y_pred)),
        "hamming_loss": float(hamming_loss(y_true, y_pred)),
        "top1_primary_accuracy": float(accuracy_score(primary_true, primary_pred)),
    }


def tune_threshold_on_val(
    y_val: np.ndarray,
    val_probs: np.ndarray,
    primary_val: List[str],
    classes: List[str],
) -> Tuple[float, Dict[str, float]]:
    best_t = 0.50
    best_metrics = None
    best_score = -1.0
    for t in [0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
        m = compute_multilabel_metrics(y_val, val_probs, t, primary_val, classes)
        # Optimize validation macro F1, tie-breaking by exact-match accuracy
        score = m["macro_f1"] + 0.01 * m["exact_match_accuracy"]
        if score > best_score:
            best_score = score
            best_t = t
            best_metrics = m
    assert best_metrics is not None
    return best_t, best_metrics


def train_and_select() -> Dict[str, Any]:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")

    mlb = MultiLabelBinarizer(classes=SUPPORTED_CATEGORIES)
    mlb.fit([SUPPORTED_CATEGORIES])

    X_train = train_df["clean_text"].astype(str).tolist()
    y_train = binarize_labels(train_df, mlb)
    X_val = val_df["clean_text"].astype(str).tolist()
    y_val = binarize_labels(val_df, mlb)
    primary_val = val_df["primary_label"].astype(str).tolist()

    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)

    def make_features() -> FeatureUnion:
        return FeatureUnion(
            [
                (
                    "word",
                    TfidfVectorizer(
                        stop_words=NEGATION_PRESERVING_STOP_WORDS,
                        ngram_range=(1, 2),
                        min_df=1,
                        max_df=0.95,
                        sublinear_tf=True,
                        max_features=8000,
                    ),
                ),
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb",
                        ngram_range=(3, 5),
                        min_df=3,
                        max_df=0.95,
                        sublinear_tf=True,
                        max_features=12000,
                    ),
                ),
            ]
        )

    candidates = [
        {
            "name": "Baseline (Dummy Stratified)",
            "pipeline": Pipeline(
                [
                    ("features", make_features()),
                    ("clf", OneVsRestClassifier(DummyClassifier(strategy="stratified", random_state=RANDOM_SEED))),
                ]
            ),
            "param_grid": {"features__word__ngram_range": [(1, 1)]},
            "is_baseline": True,
        },
        {
            "name": "Multinomial Naive Bayes",
            "pipeline": Pipeline(
                [
                    ("features", make_features()),
                    ("clf", OneVsRestClassifier(MultinomialNB())),
                ]
            ),
            "param_grid": {
                "features__word__ngram_range": [(1, 1), (1, 2)],
                "features__word__min_df": [1, 2],
                "features__word__sublinear_tf": [True, False],
                "clf__estimator__alpha": [0.2, 0.5, 1.0],
            },
            "is_baseline": False,
        },
        {
            "name": "Logistic Regression (Balanced)",
            "pipeline": Pipeline(
                [
                    ("features", make_features()),
                    (
                        "clf",
                        OneVsRestClassifier(
                            LogisticRegression(
                                class_weight="balanced",
                                max_iter=1500,
                                random_state=RANDOM_SEED,
                            )
                        ),
                    ),
                ]
            ),
            "param_grid": {
                "features__word__ngram_range": [(1, 1), (1, 2)],
                "features__word__min_df": [1, 2],
                "features__word__max_features": [6000, 10000],
                "clf__estimator__C": [0.5, 1.0, 2.0, 4.0],
            },
            "is_baseline": False,
        },
        {
            "name": "Linear SVM (Calibrated)",
            "pipeline": Pipeline(
                [
                    ("features", make_features()),
                    (
                        "clf",
                        OneVsRestClassifier(
                            CalibratedClassifierCV(
                                LinearSVC(class_weight="balanced", random_state=RANDOM_SEED, max_iter=3000),
                                cv=3,
                                method="sigmoid",
                            )
                        ),
                    ),
                ]
            ),
            "param_grid": {
                "features__word__ngram_range": [(1, 1), (1, 2)],
                "features__word__min_df": [1, 2],
                "features__word__max_features": [6000, 10000],
                "clf__estimator__estimator__C": [0.25, 0.5, 1.0, 2.0],
            },
            "is_baseline": False,
        },
        {
            "name": "Random Forest (Balanced)",
            "pipeline": Pipeline(
                [
                    ("features", make_features()),
                    (
                        "clf",
                        OneVsRestClassifier(
                            RandomForestClassifier(
                                class_weight="balanced",
                                random_state=RANDOM_SEED,
                                n_jobs=-1,
                            )
                        ),
                    ),
                ]
            ),
            "param_grid": {
                "features__word__ngram_range": [(1, 2)],
                "features__word__min_df": [2],
                "clf__estimator__n_estimators": [150, 250],
                "clf__estimator__max_depth": [None, 30],
            },
            "is_baseline": False,
        },
    ]

    comparison_rows: List[Dict[str, Any]] = []
    best_model_name = None
    best_pipeline = None
    best_threshold = 0.50
    best_val_macro_f1 = -1.0
    best_params: Dict[str, Any] = {}

    for spec in candidates:
        t0 = time.perf_counter()
        print(f"Training & tuning: {spec['name']} ...")
        gs = GridSearchCV(
            estimator=spec["pipeline"],
            param_grid=spec["param_grid"],
            scoring="f1_macro",
            cv=cv,
            n_jobs=-1,
            refit=True,
        )
        gs.fit(X_train, y_train)
        fit_secs = time.perf_counter() - t0

        val_probs = gs.best_estimator_.predict_proba(X_val)
        opt_t, val_metrics = tune_threshold_on_val(y_val, val_probs, primary_val, SUPPORTED_CATEGORIES)

        row = {
            "model_name": spec["name"],
            "is_baseline": spec["is_baseline"],
            "cv_train_macro_f1": round(float(gs.best_score_), 4),
            "optimal_threshold": opt_t,
            "val_macro_f1": round(val_metrics["macro_f1"], 4),
            "val_micro_f1": round(val_metrics["micro_f1"], 4),
            "val_weighted_f1": round(val_metrics["weighted_f1"], 4),
            "val_macro_precision": round(val_metrics["macro_precision"], 4),
            "val_macro_recall": round(val_metrics["macro_recall"], 4),
            "val_exact_match_accuracy": round(val_metrics["exact_match_accuracy"], 4),
            "val_hamming_loss": round(val_metrics["hamming_loss"], 4),
            "val_top1_primary_accuracy": round(val_metrics["top1_primary_accuracy"], 4),
            "fit_seconds": round(fit_secs, 2),
            "best_params": json.dumps({k: str(v) for k, v in gs.best_params_.items()}),
        }
        comparison_rows.append(row)
        print(
            f"  -> CV Macro-F1={row['cv_train_macro_f1']:.4f} | Val Macro-F1={row['val_macro_f1']:.4f} "
            f"(thr={opt_t:.2f}) | Top1-Acc={row['val_top1_primary_accuracy']:.4f} | {fit_secs:.1f}s"
        )

        if not spec["is_baseline"] and val_metrics["macro_f1"] > best_val_macro_f1:
            best_val_macro_f1 = val_metrics["macro_f1"]
            best_model_name = spec["name"]
            best_pipeline = gs.best_estimator_
            best_threshold = opt_t
            best_params = {k: (list(v) if isinstance(v, tuple) else v) for k, v in gs.best_params_.items()}

    assert best_pipeline is not None and best_model_name is not None

    comp_df = pd.DataFrame(comparison_rows).sort_values(by="val_macro_f1", ascending=False).reset_index(drop=True)
    comp_df.to_csv(REPORTS_DIR / "model_comparison.csv", index=False, encoding="utf-8")

    model_bundle = {
        "pipeline": best_pipeline,
        "classes": SUPPORTED_CATEGORIES,
        "optimal_threshold": best_threshold,
        "uncertainty_threshold": max(0.25, round(best_threshold - 0.08, 2)),
        "model_name": best_model_name,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(model_bundle, MODELS_DIR / "best_model.joblib")

    features = best_pipeline.named_steps["features"]
    vocab_size = sum(len(t.vocabulary_) for _, t in features.transformer_list)
    metadata = {
        "selected_model": best_model_name,
        "selection_criterion": "Validation Macro F1-score with per-class reliability and linear feature explainability",
        "classes": SUPPORTED_CATEGORIES,
        "optimal_threshold": best_threshold,
        "uncertainty_threshold": model_bundle["uncertainty_threshold"],
        "best_hyperparameters": best_params,
        "tfidf_vocabulary_size": int(vocab_size),
        "train_records": int(len(train_df)),
        "val_records": int(len(val_df)),
        "validation_macro_f1": round(best_val_macro_f1, 4),
        "random_seed": RANDOM_SEED,
        "trained_at": model_bundle["trained_at"],
        "is_calibrated": "Calibrated" in best_model_name or "Logistic Regression" in best_model_name,
    }
    (MODELS_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"\nSelected best model: {best_model_name} (Val Macro-F1={best_val_macro_f1:.4f}, threshold={best_threshold})")
    return metadata


if __name__ == "__main__":
    train_and_select()
