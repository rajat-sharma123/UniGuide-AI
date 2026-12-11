"""Inference module loading the persisted Scikit-learn model bundle once."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

import joblib
import numpy as np

from ml.explain import explain_prediction
from ml.nlp_pipeline import run_nlp_stage

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "best_model.joblib"
META_PATH = ROOT_DIR / "models" / "model_metadata.json"

ALL_DIRECTORY_CATEGORIES: List[str] = [
    "Academic Support",
    "Financial Assistance",
    "Emotional Wellbeing and Counselling",
    "Accommodation and Housing",
    "Career and Placement Support",
    "Administrative and Campus Support",
    "Accessibility and Disability Support",
    "Social Connection and Student Belonging",
]


@lru_cache(maxsize=1)
def load_model_bundle() -> Dict[str, Any]:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Trained model not found at {MODEL_PATH}. Run `python -m ml.train` first.")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_model_metadata() -> Dict[str, Any]:
    if META_PATH.exists():
        return json.loads(META_PATH.read_text(encoding="utf-8"))
    bundle = load_model_bundle()
    return {
        "selected_model": bundle.get("model_name", "Unknown"),
        "classes": bundle.get("classes", []),
        "optimal_threshold": bundle.get("optimal_threshold", 0.5),
    }


def predict_support_needs(text: str, manual_categories: List[str] | None = None) -> Dict[str, Any]:
    """Run Stage-1 NLP preprocessing/cues followed by Stage-2 Scikit-learn ML inference."""
    bundle = load_model_bundle()
    meta = load_model_metadata()
    pipeline = bundle["pipeline"]
    classes: List[str] = list(bundle["classes"])
    threshold = float(bundle["optimal_threshold"])
    uncertainty_threshold = float(bundle.get("uncertainty_threshold", max(0.32, threshold - 0.08)))
    is_calibrated = bool(meta.get("is_calibrated", False))

    # Stage 1: NLP normalization, negation/token extraction & semantic cue analysis
    nlp = run_nlp_stage(text or "")
    sanitized = nlp["sanitized_text"]
    clean = nlp["clean_text"]
    content_tokens = nlp["content_tokens"]
    manual = [c for c in (manual_categories or []) if c in ALL_DIRECTORY_CATEGORIES]

    nlp_summary = {
        "pipeline_order": "NLP -> ML",
        "tokens_count": len(nlp["tokens"]),
        "negations_detected": nlp["negations"],
        "emotional_cues": nlp["emotional_cues"],
        "explicit_domain_cues": nlp["explicit_domains"],
        "disambiguation_note": nlp["disambiguation_note"],
    }

    if len(clean) < 5 or len(nlp["tokens"]) < 2:
        return {
            "sanitized_text": sanitized,
            "predicted_categories": manual,
            "model_predicted_categories": [],
            "category_probabilities": {c: 0.0 for c in classes},
            "nlp_analysis": nlp_summary,
            "is_calibrated": is_calibrated,
            "is_uncertain": True,
            "uncertainty_reason": (
                "Your message is very brief. Please share a sentence or two about what you need help with, "
                "select categories manually, or request human assistance."
            ),
            "clarification_prompt": (
                "Could you tell us briefly whether this relates to coursework/exams, fees/scholarships, "
                "housing/hostel, stress/wellbeing, career/internships, or campus administration?"
            ),
            "contributing_phrases": [],
            "category_explanations": [],
            "model_name": bundle.get("model_name"),
            "decision_threshold": threshold,
        }

    # Stage 2: Scikit-learn TF-IDF + Logistic Regression multi-label scoring
    probs = np.asarray(pipeline.predict_proba([clean])[0], dtype=float)
    prob_map = {classes[i]: round(float(probs[i]), 4) for i in range(len(classes))}

    # Multi-label threshold selection
    predicted = [classes[i] for i in range(len(classes)) if probs[i] >= threshold]

    sorted_indices = np.argsort(-probs)
    top_prob = float(probs[sorted_indices[0]])
    second_prob = float(probs[sorted_indices[1]]) if len(sorted_indices) > 1 else 0.0

    # Check TF-IDF vocabulary coverage and non-trivial content words for uncertainty detection
    explanation = explain_prediction(pipeline, clean, classes, probs, predicted)
    matched_tokens = explanation["matched_token_count"]

    is_uncertain = False
    uncertainty_reason = None
    clarification_prompt = None

    has_nlp_cue = bool(nlp["emotional_cues"] or nlp["explicit_domains"])
    if not has_nlp_cue and (
        matched_tokens < 2 or len(content_tokens) < 2 or top_prob < uncertainty_threshold
    ):
        is_uncertain = True
        predicted = []
        uncertainty_reason = (
            "Your concern does not strongly match a single trained support pattern, so we avoid guessing confidently."
        )
        clarification_prompt = (
            "Please select one or more categories below that feel closest, add a little more context, "
            "or connect directly with Student Welfare for human guidance."
        )
    elif not predicted and top_prob >= uncertainty_threshold:
        # Between uncertainty floor and decision threshold -> surface top-1 tentatively with uncertainty note
        top_cat = classes[int(sorted_indices[0])]
        predicted = [top_cat]
        is_uncertain = True
        uncertainty_reason = (
            f"Moderate signal for {top_cat}, but below our high-confidence threshold ({threshold:.2f})."
        )
        clarification_prompt = "Please confirm or adjust the suggested support categories below before routing."
    elif len(predicted) == 1 and second_prob >= max(0.32, threshold - 0.07):
        # Surface genuine multi-need candidate if second label is very close
        sec_cat = classes[int(sorted_indices[1])]
        if sec_cat not in predicted:
            predicted.append(sec_cat)
            explanation = explain_prediction(pipeline, clean, classes, probs, predicted)

    # Fuse Stage-1 NLP semantic cues with Stage-2 ML predictions so OOV personal/relationship
    # phrases (e.g. "struggling with my ex", "break up") are not misrouted by char n-grams.
    routing_context = None
    suggested = list(predicted)
    if nlp["relationship_matches"]:
        routing_context = (
            "Stage-1 NLP detected a personal/relationship concern ("
            + ", ".join(f'"{m}"' for m in nlp["relationship_matches"][:2])
            + "). Emotional Wellbeing and Counselling is suggested first; "
            "spurious academic/admin keyword matches are filtered unless explicitly mentioned."
        )
        suggested = ["Emotional Wellbeing and Counselling"]
        for domain in nlp["explicit_domains"]:
            if domain not in suggested:
                suggested.append(domain)
        is_uncertain = False
        uncertainty_reason = None
        clarification_prompt = None
    elif nlp["distress_matches"]:
        suggested = [
            cat
            for cat in suggested
            if cat not in {"Academic Support", "Administrative and Campus Support"}
            or cat in nlp["explicit_domains"]
            or prob_map.get(cat, 0.0) >= 0.70
        ]
        if "Emotional Wellbeing and Counselling" not in suggested:
            suggested.insert(0, "Emotional Wellbeing and Counselling")
        for domain in nlp["explicit_domains"]:
            if domain not in suggested:
                suggested.append(domain)
        routing_context = (
            "Stage-1 NLP detected emotional wellbeing cues ("
            + ", ".join(f'"{m}"' for m in nlp["distress_matches"][:2])
            + ") and aligned the Stage-2 ML routing accordingly."
        )
        is_uncertain = False
        uncertainty_reason = None
        clarification_prompt = None

    combined = list(dict.fromkeys(suggested + manual))

    return {
        "sanitized_text": sanitized,
        "predicted_categories": combined,
        "routing_context": routing_context,
        "nlp_analysis": nlp_summary,
        "model_predicted_categories": predicted,
        "category_probabilities": prob_map,
        "is_calibrated": is_calibrated,
        "is_uncertain": is_uncertain,
        "uncertainty_reason": uncertainty_reason,
        "clarification_prompt": clarification_prompt,
        "contributing_phrases": explanation["contributing_phrases"],
        "category_explanations": explanation["category_explanations"],
        "model_name": bundle.get("model_name"),
        "decision_threshold": threshold,
    }
