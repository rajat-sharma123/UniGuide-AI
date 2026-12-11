"""Explainable AI module for UniGuide AI TF-IDF + linear/calibrated classifiers."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np


def _extract_class_weights(estimator: Any) -> np.ndarray | None:
    """Return 1D feature weight vector for a binary estimator inside OneVsRestClassifier."""
    if hasattr(estimator, "coef_"):
        return np.asarray(estimator.coef_[0], dtype=float)
    if hasattr(estimator, "calibrated_classifiers_") and estimator.calibrated_classifiers_:
        coefs = []
        for cc in estimator.calibrated_classifiers_:
            inner = getattr(cc, "estimator", None) or getattr(cc, "base_estimator", None)
            if inner is not None and hasattr(inner, "coef_"):
                coefs.append(np.asarray(inner.coef_[0], dtype=float))
        if coefs:
            return np.mean(coefs, axis=0)
    if hasattr(estimator, "feature_log_prob_"):
        log_prob = np.asarray(estimator.feature_log_prob_, dtype=float)
        if log_prob.shape[0] >= 2:
            return log_prob[1] - log_prob[0]
    if hasattr(estimator, "feature_importances_"):
        return np.asarray(estimator.feature_importances_, dtype=float)
    return None


def explain_prediction(
    pipeline: Any,
    clean_text: str,
    classes: List[str],
    probs: np.ndarray,
    predicted_categories: List[str],
    top_k_terms: int = 5,
) -> Dict[str, Any]:
    """Explain which words/phrases in the student's input drove each predicted support category."""
    if "features" in pipeline.named_steps:
        features = pipeline.named_steps["features"]
        word_tfidf = dict(features.transformer_list)["word"]
    else:
        word_tfidf = pipeline.named_steps["tfidf"]

    clf = pipeline.named_steps["clf"]
    feature_names = word_tfidf.get_feature_names_out()
    x_word = word_tfidf.transform([clean_text])

    nonzero_cols = x_word.nonzero()[1]
    nonzero_vals = {int(col): float(x_word[0, col]) for col in nonzero_cols}

    target_cats = predicted_categories if predicted_categories else [classes[int(np.argmax(probs))]]
    category_explanations: List[Dict[str, Any]] = []
    all_contributing_phrases: List[str] = []

    for cat in target_cats:
        if cat not in classes:
            continue
        c_idx = classes.index(cat)
        est = clf.estimators_[c_idx]
        weights = _extract_class_weights(est)

        term_scores = []
        if weights is not None:
            for col_idx, tfidf_val in nonzero_vals.items():
                if col_idx < len(weights):
                    contrib = tfidf_val * float(weights[col_idx])
                    if contrib > 0:
                        term_scores.append((str(feature_names[col_idx]), contrib))

        term_scores.sort(key=lambda pair: pair[1], reverse=True)
        top_terms = [
            {"phrase": term, "contribution": round(score, 4)}
            for term, score in term_scores[:top_k_terms]
        ]
        for t in top_terms:
            if t["phrase"] not in all_contributing_phrases:
                all_contributing_phrases.append(t["phrase"])

        phrase_list = ", ".join(f'"{t["phrase"]}"' for t in top_terms[:3])
        if phrase_list:
            summary = f"Matched {cat} based on key phrases such as {phrase_list}."
        else:
            summary = (
                f"Assigned tentative relevance to {cat} from overall phrasing; "
                "please confirm or adjust categories below."
            )

        category_explanations.append(
            {
                "category": cat,
                "probability": round(float(probs[c_idx]), 4),
                "contributing_phrases": top_terms,
                "explanation": summary,
            }
        )

    return {
        "matched_token_count": int(len(nonzero_cols)),
        "contributing_phrases": all_contributing_phrases[:8],
        "category_explanations": category_explanations,
    }
