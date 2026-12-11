"""Automated tests for dataset integrity, preprocessing, leakage prevention, and trained ML inference."""

from pathlib import Path
import json
import pandas as pd

from ml.preprocess import (
    CORPUS_PATH,
    PROCESSED_DIR,
    SUPPORTED_CATEGORIES,
    normalize_text,
    scrub_pii,
)
from ml.predict import load_model_bundle, predict_support_needs

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_raw_and_processed_datasets_exist():
    raw_dir = ROOT_DIR / "data" / "raw"
    assert raw_dir.exists()
    raw_files = list(raw_dir.iterdir())
    assert len(raw_files) >= 6
    assert CORPUS_PATH.exists()
    manifest_path = ROOT_DIR / "data" / "dataset_manifest.json"
    assert manifest_path.exists()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["total_processed_records"] > 1000
    assert len(manifest["source_datasets"]) >= 6


def test_no_data_leakage_across_splits():
    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DIR / "test.csv")

    assert len(train_df) > len(val_df) > 0
    assert len(test_df) > 0

    tr_g = set(train_df["group_id"].astype(str))
    va_g = set(val_df["group_id"].astype(str))
    te_g = set(test_df["group_id"].astype(str))
    assert not (tr_g & va_g)
    assert not (tr_g & te_g)
    assert not (va_g & te_g)

    tr_t = set(train_df["clean_text"].astype(str))
    va_t = set(val_df["clean_text"].astype(str))
    te_t = set(test_df["clean_text"].astype(str))
    assert not (tr_t & va_t)
    assert not (tr_t & te_t)
    assert not (va_t & te_t)


def test_preprocessing_preserves_negations_and_scrubs_pii():
    sample = "Email me at student@example.edu or call 9876543210. I cannot concentrate and won't finish."
    scrubbed = scrub_pii(sample)
    assert "student@example.edu" not in scrubbed
    assert "9876543210" not in scrubbed
    norm = normalize_text(sample)
    assert "cannot" in norm
    assert "will not" in norm


def test_model_bundle_loads_and_predicts():
    bundle = load_model_bundle()
    assert "pipeline" in bundle
    assert list(bundle["classes"]) == SUPPORTED_CATEGORIES

    res = predict_support_needs("I am confused about internships and career opportunities.")
    assert "Career and Placement Support" in res["predicted_categories"]
    assert res["is_uncertain"] is False
    assert len(res["contributing_phrases"]) > 0


def test_empty_and_uncertain_inputs_handled_safely():
    empty_res = predict_support_needs("   ")
    assert empty_res["is_uncertain"] is True
    assert empty_res["predicted_categories"] == []

    vague_res = predict_support_needs("I do not know what to do.")
    assert vague_res["is_uncertain"] is True
    assert vague_res["clarification_prompt"] is not None
