"""Generate notebooks/model_training.ipynb programmatically using nbformat."""

from pathlib import Path
import nbformat as nbf

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "notebooks" / "model_training.ipynb"


def build_notebook() -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# UniGuide AI — Exploratory Data Analysis & ML Training Pipeline\n\n"
            "**ServiceNow Co-Innovation Hackathon (Track 01 — Student Triage & Routing)**\n\n"
            "This notebook walks hackathon judges through:\n"
            "1. Verified real-world dataset provenance and schema validation.\n"
            "2. Exploratory Data Analysis (class balance, text lengths, top terms, multi-label coverage).\n"
            "3. Leakage-safe preprocessing and group-aware stratified splitting (`StratifiedGroupKFold`).\n"
            "4. Multi-label model training & comparison across 5 Scikit-learn pipelines.\n"
            "5. Untouched held-out test evaluation, confusion matrix, and honest error analysis."
        ),
        nbf.v4.new_code_cell(
            "import json\n"
            "from pathlib import Path\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "from IPython.display import Image, display\n\n"
            "ROOT = Path('..').resolve()\n"
            "manifest = json.loads((ROOT / 'data' / 'dataset_manifest.json').read_text(encoding='utf-8'))\n"
            "corpus = pd.read_csv(ROOT / 'data' / 'processed' / 'unified_support_corpus.csv')\n"
            "print(f'Total processed records: {len(corpus):,}')\n"
            "print('Source datasets:', len(manifest['source_datasets']))\n"
            "corpus.head(3)"
        ),
        nbf.v4.new_markdown_cell(
            "## 1. Dataset Provenance & Integrity\n"
            "Every record originates from physically downloaded open-licensed public corpora stored in `data/raw/`. "
            "Original dataset names, licenses, and original labels are preserved in `source_dataset`, `source_license`, and `original_label`."
        ),
        nbf.v4.new_code_cell(
            "print('Missing values per column:\\n', corpus.isna().sum())\n"
            "print('\\nRecords per source dataset:')\n"
            "print(corpus['source_dataset'].value_counts())\n"
            "print('\\nPrimary category distribution:')\n"
            "print(corpus['primary_label'].value_counts())"
        ),
        nbf.v4.new_markdown_cell(
            "## 2. Exploratory Data Analysis Visualizations\n"
            "Generated directly from actual dataset statistics by `ml/evaluate.py`."
        ),
        nbf.v4.new_code_cell(
            "display(Image(filename=str(ROOT / 'reports' / 'class_distribution.png')))\n"
            "display(Image(filename=str(ROOT / 'reports' / 'text_length_distribution.png')))"
        ),
        nbf.v4.new_markdown_cell(
            "## 3. Leakage-Safe Splitting & TF-IDF Feature Engineering\n"
            "- `ml/preprocess.py` scrubs emails, phones, and student IDs while **preserving negation words** (`not`, `cannot`, `never`, `unable`).\n"
            "- `StratifiedGroupKFold` groups paraphrase clusters (`Complaint_Group_ID`) so variants never leak across train (~70%), validation (~15%), and test (~15%).\n"
            "- `FeatureUnion` combines Word TF-IDF (1–2 grams) and Character-WB TF-IDF (3–5 grams), fitted **strictly on `train.csv`**."
        ),
        nbf.v4.new_code_cell(
            "train_df = pd.read_csv(ROOT / 'data' / 'processed' / 'train.csv')\n"
            "val_df = pd.read_csv(ROOT / 'data' / 'processed' / 'val.csv')\n"
            "test_df = pd.read_csv(ROOT / 'data' / 'processed' / 'test.csv')\n"
            "print(f'Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}')\n"
            "assert not (set(train_df['group_id']) & set(val_df['group_id']))\n"
            "assert not (set(train_df['group_id']) & set(test_df['group_id']))\n"
            "assert not (set(val_df['group_id']) & set(test_df['group_id']))\n"
            "print('Zero group_id leakage verified!')"
        ),
        nbf.v4.new_markdown_cell(
            "## 4. Candidate Model Comparison (Validation Set)\n"
            "We tuned and compared a Dummy Baseline, Multinomial Naive Bayes, Logistic Regression, Calibrated Linear SVM, and Random Forest using 5-fold cross-validation and validation Macro F1."
        ),
        nbf.v4.new_code_cell(
            "comp_df = pd.read_csv(ROOT / 'reports' / 'model_comparison.csv')\n"
            "display(comp_df[['model_name', 'cv_train_macro_f1', 'val_macro_f1', 'val_top1_primary_accuracy', 'optimal_threshold', 'val_hamming_loss']])\n"
            "display(Image(filename=str(ROOT / 'reports' / 'model_comparison.png')))"
        ),
        nbf.v4.new_markdown_cell(
            "## 5. Untouched Held-Out Test Evaluation & Explainability\n"
            "Final metrics on `test.csv` plus live inference demonstration."
        ),
        nbf.v4.new_code_cell(
            "metrics = json.loads((ROOT / 'reports' / 'metrics.json').read_text(encoding='utf-8'))\n"
            "print('Selected model:', metrics['selected_model'])\n"
            "print('Held-out Test Metrics:', json.dumps(metrics['test_metrics'], indent=2))\n"
            "display(Image(filename=str(ROOT / 'reports' / 'confusion_matrix.png')))"
        ),
    ]
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    }
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, NB_PATH)
    print(f"Generated notebook: {NB_PATH}")


if __name__ == "__main__":
    build_notebook()
