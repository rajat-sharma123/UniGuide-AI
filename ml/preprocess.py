"""Reproducible preprocessing and leakage-safe dataset splitting for UniGuide AI."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.model_selection import StratifiedGroupKFold

ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CORPUS_PATH = PROCESSED_DIR / "unified_support_corpus.csv"

RANDOM_SEED = 42

SUPPORTED_CATEGORIES: List[str] = [
    "Academic Support",
    "Financial Assistance",
    "Emotional Wellbeing and Counselling",
    "Accommodation and Housing",
    "Career and Placement Support",
    "Administrative and Campus Support",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}|\d{8,12})")
STUDENT_ID_RE = re.compile(r"\b(?:id|roll|reg|student\s*id)[:#\s-]*[A-Za-z0-9-]{5,15}\b", re.IGNORECASE)

# Preserve negations and meaningful context while removing noisy URLs/punctuation.
URL_RE = re.compile(r"https?://\S+|www\.\S+")
MULTISPACE_RE = re.compile(r"\s+")

# Common contractions expanded so negations ("cannot", "do not", "won't") stay explicit.
CONTRACTIONS: Dict[str, str] = {
    "can't": "cannot",
    "won't": "will not",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "isn't": "is not",
    "aren't": "are not",
    "wasn't": "was not",
    "weren't": "were not",
    "haven't": "have not",
    "hasn't": "has not",
    "couldn't": "could not",
    "shouldn't": "should not",
    "wouldn't": "would not",
    "i'm": "i am",
    "i've": "i have",
    "i'll": "i will",
    "i'd": "i would",
    "it's": "it is",
    "that's": "that is",
}

SPELLING_VARIANTS: Dict[str, str] = {
    "counsellor": "counselor",
    "counsellors": "counselors",
    "counselling": "counseling",
    "examinations": "examination",
    "exams": "exam",
    "accommodations": "accommodation",
    "internships": "internship",
    "scholarships": "scholarship",
    "tuitions": "tuition",
    "fees": "fee",
    "programme": "program",
    "organise": "organize",
    "centre": "center",
}

NEGATION_KEEP = {
    "no", "not", "nor", "cannot", "never", "neither", "none", "nothing",
    "nowhere", "without", "unable", "hardly", "barely", "against",
}
NEGATION_PRESERVING_STOP_WORDS = sorted(set(ENGLISH_STOP_WORDS) - NEGATION_KEEP)


def scrub_pii(text: str) -> str:
    if not isinstance(text, str):
        return ""
    cleaned = EMAIL_RE.sub("[redacted_email]", text)
    cleaned = PHONE_RE.sub("[redacted_phone]", cleaned)
    cleaned = STUDENT_ID_RE.sub("[redacted_id]", cleaned)
    return cleaned


def normalize_text(text: str) -> str:
    """Normalize text while explicitly preserving negation terms and domain context."""
    if not isinstance(text, str):
        return ""
    cleaned = scrub_pii(text).lower()
    cleaned = URL_RE.sub(" ", cleaned)
    for k, v in CONTRACTIONS.items():
        cleaned = re.sub(rf"\b{re.escape(k)}\b", v, cleaned)
    for k, v in SPELLING_VARIANTS.items():
        cleaned = re.sub(rf"\b{re.escape(k)}\b", v, cleaned)
    # Keep letters, numbers, basic apostrophes/hyphens replaced with spaces
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    cleaned = MULTISPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def parse_labels(label_str: str) -> List[str]:
    if not isinstance(label_str, str) or not label_str.strip():
        return []
    parts = [p.strip() for p in label_str.split("|") if p.strip()]
    return [p for p in parts if p in SUPPORTED_CATEGORIES]


def load_and_clean_corpus(corpus_path: Path = CORPUS_PATH) -> pd.DataFrame:
    """Load corpus, validate labels, remove missing/duplicate normalized entries."""
    df = pd.read_csv(corpus_path)
    df = df.dropna(subset=["text", "labels", "primary_label"]).copy()
    df["text"] = df["text"].astype(str).map(scrub_pii)
    df["clean_text"] = df["text"].map(normalize_text)
    df = df[df["clean_text"].str.len() >= 10].copy()
    df["label_list"] = df["labels"].map(parse_labels)
    df = df[df["label_list"].map(len) > 0].copy()
    df = df[df["primary_label"].isin(SUPPORTED_CATEGORIES)].copy()

    # Deduplicate by normalized text to prevent near-exact duplicates across splits
    df = df.drop_duplicates(subset=["clean_text"]).reset_index(drop=True)
    if "group_id" not in df.columns:
        df["group_id"] = df["clean_text"]
    df["group_id"] = df["group_id"].fillna(df["clean_text"]).astype(str)
    return df


def split_leakage_safe(
    df: pd.DataFrame, random_seed: int = RANDOM_SEED
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create ~70% train / ~15% validation / ~15% test stratified group-aware splits.

    Grouping by `group_id` guarantees paraphrase groups (e.g. Complaint_Group_ID in
    alaminxpro/university-students-complaints) never span across splits.
    """
    # Step 1: 7-fold StratifiedGroupKFold -> 5 folds train (~71.4%), 1 fold val (~14.3%), 1 fold test (~14.3%)
    sgkf = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=random_seed)
    folds = np.zeros(len(df), dtype=int)
    for fold_idx, (_, test_idx) in enumerate(sgkf.split(df, df["primary_label"], df["group_id"])):
        folds[test_idx] = fold_idx

    train_df = df[folds < 5].copy().reset_index(drop=True)
    val_df = df[folds == 5].copy().reset_index(drop=True)
    test_df = df[folds == 6].copy().reset_index(drop=True)

    # Sanity assertion: zero group_id overlap and zero clean_text overlap across splits
    tr_g, va_g, te_g = set(train_df["group_id"]), set(val_df["group_id"]), set(test_df["group_id"])
    assert not (tr_g & va_g), "Data leakage detected: group_id overlap between train and val"
    assert not (tr_g & te_g), "Data leakage detected: group_id overlap between train and test"
    assert not (va_g & te_g), "Data leakage detected: group_id overlap between val and test"

    return train_df, val_df, test_df


def prepare_and_save_splits(corpus_path: Path = CORPUS_PATH) -> Dict[str, pd.DataFrame]:
    df = load_and_clean_corpus(corpus_path)
    train_df, val_df, test_df = split_leakage_safe(df)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(PROCESSED_DIR / "train.csv", index=False, encoding="utf-8")
    val_df.to_csv(PROCESSED_DIR / "val.csv", index=False, encoding="utf-8")
    test_df.to_csv(PROCESSED_DIR / "test.csv", index=False, encoding="utf-8")
    return {"full": df, "train": train_df, "val": val_df, "test": test_df}


if __name__ == "__main__":
    splits = prepare_and_save_splits()
    for name, part in splits.items():
        print(f"{name:6s}: {len(part):4d} rows | primary dist: {part['primary_label'].value_counts().to_dict()}")
