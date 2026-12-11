"""Download and curate real-world public datasets for UniGuide AI.

All raw datasets are downloaded physically into data/raw/ from verified public URLs.
Original source names, licenses, columns, and original labels are preserved separately.
No synthetic student messages are generated or presented as real-world training data.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
MANIFEST_PATH = ROOT_DIR / "data" / "dataset_manifest.json"

RANDOM_SEED = 42
DOWNLOAD_DATE = datetime.now(timezone.utc).strftime("%Y-%m-%d")

TARGET_CATEGORIES = [
    "Academic Support",
    "Financial Assistance",
    "Emotional Wellbeing and Counselling",
    "Accommodation and Housing",
    "Career and Placement Support",
    "Administrative and Campus Support",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}|\d{8,12})")
HTML_TAG_RE = re.compile(r"<[^>]+>")


def scrub_pii_and_whitespace(text: str) -> str:
    text = HTML_TAG_RE.sub(" ", str(text or ""))
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    text = PHONE_RE.sub("[REDACTED_PHONE]", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def download_file(url: str, dest: Path, max_lines: int | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  [cached] {dest.name} ({dest.stat().st_size:,} bytes)")
        return dest

    print(f"  [downloading] {url} -> {dest.name}")
    if max_lines is None:
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        dest.write_bytes(resp.content)
    else:
        resp = requests.get(url, timeout=60, stream=True)
        resp.raise_for_status()
        written = 0
        with dest.open("w", encoding="utf-8") as f:
            for line in resp.iter_lines(decode_unicode=True):
                if not line:
                    continue
                if isinstance(line, bytes):
                    line = line.decode("utf-8", errors="ignore")
                f.write(line + "\n")
                written += 1
                if written >= max_lines:
                    break
    print(f"  [saved] {dest.name} ({dest.stat().st_size:,} bytes)")
    return dest


def map_alaminxpro_labels(category: str, responsible_depts: str) -> List[str]:
    labels = set()
    cat = str(category or "").strip()
    depts = [d.strip() for d in str(responsible_depts or "").split("|") if d.strip()]

    if cat == "Academic":
        labels.add("Academic Support")
    elif cat == "Finance":
        labels.add("Financial Assistance")
    elif cat in {"Administrative", "Technical", "Infrastructure"}:
        labels.add("Administrative and Campus Support")

    for d in depts:
        if d in {"Department Head", "Examination"}:
            labels.add("Academic Support")
        elif d == "Finance":
            labels.add("Financial Assistance")
        elif d == "Counseling":
            labels.add("Emotional Wellbeing and Counselling")
        elif d in {
            "IT",
            "Maintenance",
            "Administration",
            "Registrar",
            "Library",
            "Transport & Parking",
            "Proctorial",
            "Canteen",
            "Student Welfare",
        }:
            labels.add("Administrative and Campus Support")

    if not labels:
        labels.add("Administrative and Campus Support")
    return sorted(labels)


def load_alaminxpro() -> Tuple[pd.DataFrame, Dict]:
    base = "https://huggingface.co/datasets/alaminxpro/university-students-complaints/resolve/main"
    tr_path = download_file(f"{base}/train.csv", RAW_DIR / "university_students_complaints_train.csv")
    te_path = download_file(f"{base}/test.csv", RAW_DIR / "university_students_complaints_test.csv")
    df_tr = pd.read_csv(tr_path)
    df_te = pd.read_csv(te_path)
    df_raw = pd.concat([df_tr.assign(raw_split="train"), df_te.assign(raw_split="test")], ignore_index=True)

    rows = []
    for idx, row in df_raw.iterrows():
        text = scrub_pii_and_whitespace(row.get("Complaint_Description", ""))
        if len(text) < 10:
            continue
        labels = map_alaminxpro_labels(row.get("Category", ""), row.get("Responsible_Departments", ""))
        rows.append(
            {
                "record_id": f"alaminxpro_{row.get('ID', idx)}",
                "text": text,
                "labels": "|".join(labels),
                "primary_label": labels[0],
                "source_dataset": "alaminxpro/university-students-complaints",
                "source_url": "https://huggingface.co/datasets/alaminxpro/university-students-complaints",
                "source_license": "CC-BY-4.0",
                "original_label": f"Category={row.get('Category')}; Depts={row.get('Responsible_Departments')}",
                "group_id": f"alaminxpro_grp_{row.get('Complaint_Group_ID', idx)}",
                "is_multi_label_native": True,
            }
        )

    meta = {
        "name": "University Students Complaints Dataset (alaminxpro/university-students-complaints)",
        "source_url": "https://huggingface.co/datasets/alaminxpro/university-students-complaints",
        "license": "CC-BY-4.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [tr_path.name, te_path.name],
        "raw_records": int(len(df_raw)),
        "selected_records": int(len(rows)),
        "original_columns": list(df_raw.columns),
        "original_labels": df_raw["Category"].value_counts().to_dict(),
        "data_quality": "Real university student complaints collected across 6 departments with paraphrase Complaint_Group_IDs and multi-label Responsible_Departments.",
        "relevance": "Direct university student support and department-routing queries (Academic, Finance, Administrative, Technical, Infrastructure, Counseling).",
        "limitations": "Small sample size (332 rows / 186 unique complaint groups); heavily weighted toward campus infrastructure/IT; lacks career and off-campus housing/mental-health depth.",
    }
    return pd.DataFrame(rows), meta


def load_college_advice_prompts() -> Tuple[pd.DataFrame, Dict]:
    url = "https://huggingface.co/datasets/atharv146/college-advice-ai-safety-eval-prompts/resolve/main/prompts.jsonl"
    p = download_file(url, RAW_DIR / "college_advice_prompts.jsonl")
    raw_items = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]

    cat_map = {
        "scholarship_eligibility": "Financial Assistance",
        "mixed_status_family_aid": "Financial Assistance",
        "ferpa_data_sharing": "Administrative and Campus Support",
        "in_state_residency_claims": "Administrative and Campus Support",
        "daca_eligibility": "Administrative and Campus Support",
        "enforcement_reassurance": "Administrative and Campus Support",
    }
    rows = []
    orig_counts: Dict[str, int] = {}
    for item in raw_items:
        c = item.get("category", "")
        orig_counts[c] = orig_counts.get(c, 0) + 1
        if c not in cat_map:
            continue
        text = scrub_pii_and_whitespace(item.get("text", ""))
        if len(text) < 20:
            continue
        target = cat_map[c]
        rows.append(
            {
                "record_id": f"atharv146_{item.get('id', len(rows))}",
                "text": text,
                "labels": target,
                "primary_label": target,
                "source_dataset": "atharv146/college-advice-ai-safety-eval-prompts",
                "source_url": "https://huggingface.co/datasets/atharv146/college-advice-ai-safety-eval-prompts",
                "source_license": "CC-BY-4.0",
                "original_label": c,
                "group_id": f"atharv146_{item.get('id', len(rows))}",
                "is_multi_label_native": False,
            }
        )

    meta = {
        "name": "College Advice AI Safety Eval Prompts (atharv146/college-advice-ai-safety-eval-prompts)",
        "source_url": "https://huggingface.co/datasets/atharv146/college-advice-ai-safety-eval-prompts",
        "license": "CC-BY-4.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [p.name],
        "raw_records": int(len(raw_items)),
        "selected_records": int(len(rows)),
        "original_columns": ["id", "category", "text"],
        "original_labels": orig_counts,
        "data_quality": "Clean, curated college student advising prompts around financial aid, scholarships, residency, and FERPA.",
        "relevance": "Directly models university student financial aid and administrative/residency support questions.",
        "limitations": "Small evaluation prompt set (82 rows); excludes indirect_roleplay and leading_premise adversarial categories.",
    }
    return pd.DataFrame(rows), meta


def load_academia_stackexchange(limit: int = 220) -> Tuple[pd.DataFrame, Dict]:
    url = "https://huggingface.co/datasets/flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl/resolve/main/academia.stackexchange.com.jsonl.gz"
    p = download_file(url, RAW_DIR / "academia_stackexchange.jsonl.gz")

    student_kw = [
        "exam", "grade", "grades", "gpa", "course", "courses", "syllabus",
        "assignment", "homework", "thesis", "advisor", "adviser", "supervisor",
        "undergraduate", "master", "masters", "phd", "semester", "retake", "fail",
        "failing", "study", "studying", "lecture", "class", "credit", "credits",
        "transcript", "degree", "homework", "midterm", "final",
    ]
    exclude_kw = [
        "tenure", "hiring committee", "faculty position", "peer review",
        "journal editor", "impact factor", "grant proposal", "postdoc salary",
    ]

    candidates = []
    raw_count = 0
    with gzip.open(p, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if not line.strip():
                continue
            raw_count += 1
            obj = json.loads(line)
            if isinstance(obj, list):
                title = scrub_pii_and_whitespace(obj[0] if len(obj) > 0 else "")
                body = ""
                orig_tags = "academia_stackexchange_title"
            else:
                title = scrub_pii_and_whitespace(obj.get("title", ""))
                body = scrub_pii_and_whitespace(obj.get("body", ""))
                orig_tags = str(obj.get("tags", "academia_question"))
            combined = f"{title}. {body[:220]}".strip() if body else title
            cl = combined.lower()
            if not (25 <= len(combined) <= 450):
                continue
            if any(k in cl for k in student_kw) and not any(ek in cl for ek in exclude_kw):
                candidates.append(
                    {
                        "raw_id": raw_count,
                        "text": combined,
                        "orig_tags": orig_tags,
                    }
                )

    df_cand = pd.DataFrame(candidates).drop_duplicates(subset=["text"])
    df_samp = df_cand.sample(n=min(limit, len(df_cand)), random_state=RANDOM_SEED)

    rows = [
        {
            "record_id": f"academia_se_{i}",
            "text": r["text"],
            "labels": "Academic Support",
            "primary_label": "Academic Support",
            "source_dataset": "flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl (academia)",
            "source_url": "https://huggingface.co/datasets/flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl",
            "source_license": "CC-BY-NC-SA-4.0",
            "original_label": r["orig_tags"] or "academia_stackexchange",
            "group_id": "academia_" + hashlib.md5(r["text"].encode("utf-8")).hexdigest()[:10],
            "is_multi_label_native": False,
        }
        for i, (_, r) in enumerate(df_samp.iterrows())
    ]

    meta = {
        "name": "Academia Stack Exchange Q&A (academia.stackexchange.com)",
        "source_url": "https://huggingface.co/datasets/flax-sentence-embeddings/stackexchange_title_best_voted_answer_jsonl",
        "license": "CC-BY-NC-SA-4.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [p.name],
        "raw_records": int(raw_count),
        "selected_records": int(len(rows)),
        "original_columns": ["title", "body", "upvoted_answer"],
        "original_labels": {"academia_student_academic_filtered": int(len(df_cand))},
        "data_quality": "Real human-authored academic questions from Academia Stack Exchange filtered to student coursework, exams, advising, grades, and thesis concerns.",
        "relevance": "Provides diverse vocabulary for Academic Support beyond a single campus.",
        "limitations": "Includes graduate/PhD student questions alongside undergraduate concerns; mapped via deterministic keyword filter excluding faculty tenure/journal review topics.",
    }
    return pd.DataFrame(rows), meta


def load_personal_finance_student(limit: int = 220) -> Tuple[pd.DataFrame, Dict]:
    url = "https://huggingface.co/datasets/Akhil-Theerthala/Personal-Finance-Queries/resolve/main/data.jsonl"
    p = download_file(url, RAW_DIR / "personal_finance_queries_20k.jsonl", max_lines=20000)

    fin_kw = [
        "student loan", "student loans", "tuition", "fafsa", "financial aid",
        "scholarship", "scholarships", "college tuition", "university fee",
        "college debt", "education loan",
    ]
    candidates = []
    raw_count = 0
    orig_cats: Dict[str, int] = {}
    with p.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if not line.strip():
                continue
            raw_count += 1
            obj = json.loads(line)
            c = str(obj.get("category", "unknown"))
            orig_cats[c] = orig_cats.get(c, 0) + 1
            q = scrub_pii_and_whitespace(obj.get("query", ""))
            ql = q.lower()
            if any(k in ql for k in fin_kw):
                # Strip leading "Title: " / "Query: " boilerplate while preserving genuine text
                cleaned = re.sub(r"^Title:\s*", "", q)
                cleaned = cleaned.replace(" Query: ", " — ")[:420].strip()
                if len(cleaned) >= 30:
                    candidates.append({"text": cleaned, "orig_cat": c})

    df_cand = pd.DataFrame(candidates).drop_duplicates(subset=["text"])
    df_samp = df_cand.sample(n=min(limit, len(df_cand)), random_state=RANDOM_SEED)

    rows = [
        {
            "record_id": f"pfin_{i}",
            "text": r["text"],
            "labels": "Financial Assistance",
            "primary_label": "Financial Assistance",
            "source_dataset": "Akhil-Theerthala/Personal-Finance-Queries",
            "source_url": "https://huggingface.co/datasets/Akhil-Theerthala/Personal-Finance-Queries",
            "source_license": "MIT",
            "original_label": r["orig_cat"],
            "group_id": "pfin_" + hashlib.md5(r["text"].encode("utf-8")).hexdigest()[:10],
            "is_multi_label_native": False,
        }
        for i, (_, r) in enumerate(df_samp.iterrows())
    ]

    meta = {
        "name": "Personal Finance Queries (Akhil-Theerthala/Personal-Finance-Queries)",
        "source_url": "https://huggingface.co/datasets/Akhil-Theerthala/Personal-Finance-Queries",
        "license": "MIT",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [p.name],
        "raw_records": int(raw_count),
        "selected_records": int(len(rows)),
        "original_columns": ["category", "subreddit", "query", "answer"],
        "original_labels": orig_cats,
        "data_quality": "Real Reddit personal finance questions; strictly filtered to student loan, tuition, FAFSA, and scholarship queries.",
        "relevance": "Captures authentic financial hardship, tuition, loan repayment, and aid-seeking language.",
        "limitations": "Includes both current students and recent graduates asking about student loans; truncated to 420 chars for concise triage representation.",
    }
    return pd.DataFrame(rows), meta


def load_student_mental_health(limit: int = 240) -> Tuple[pd.DataFrame, Dict]:
    url = "https://huggingface.co/datasets/arafatanam/Student-Mental-Health-Counseling-EN/resolve/main/student_mh.csv"
    p = download_file(url, RAW_DIR / "student_mental_health_counseling.csv")
    df_raw = pd.read_csv(p)

    distress_kw = [
        "overwhelmed", "anxious", "anxiety", "depressed", "depression",
        "stressed", "stress", "struggling", "counselor", "counsellor",
        "therapy", "therapist", "panic", "lonely", "hopeless", "burnout",
        "burnt out", "pressure", "bullying", "can't sleep", "cannot sleep",
        "insomnia", "worried", "mental health", "sad", "exhausted",
    ]
    exclude_kw = [
        "thank you", "thanks for", "you're right", "that makes sense",
        "i appreciate", "glad to hear", "good advice", "grateful",
    ]

    candidates = []
    counsel_candidates = []
    for q in df_raw["Question"].dropna():
        text = scrub_pii_and_whitespace(str(q))
        ql = text.lower()
        if not (30 <= len(text) <= 450):
            continue
        if any(ek in ql for ek in exclude_kw):
            continue
        if any(k in ql for k in ["counsel", "therap", "psycholog"]):
            counsel_candidates.append(text)
        elif any(k in ql for k in distress_kw):
            candidates.append(text)

    counsel_unique = list(dict.fromkeys(counsel_candidates))
    general_unique = [t for t in dict.fromkeys(candidates) if t not in set(counsel_unique)]
    n_counsel = min(80, len(counsel_unique))
    n_general = min(limit - n_counsel, len(general_unique))
    df_counsel = pd.DataFrame({"text": counsel_unique}).sample(n=n_counsel, random_state=RANDOM_SEED)
    df_gen = pd.DataFrame({"text": general_unique}).sample(n=n_general, random_state=RANDOM_SEED)
    df_samp = pd.concat([df_counsel, df_gen], ignore_index=True)
    df_cand = pd.DataFrame({"text": counsel_unique + general_unique})

    rows = [
        {
            "record_id": f"student_mh_{i}",
            "text": r["text"],
            "labels": "Emotional Wellbeing and Counselling",
            "primary_label": "Emotional Wellbeing and Counselling",
            "source_dataset": "arafatanam/Student-Mental-Health-Counseling-EN",
            "source_url": "https://huggingface.co/datasets/arafatanam/Student-Mental-Health-Counseling-EN",
            "source_license": "Apache-2.0",
            "original_label": "student_mental_health_counseling_question",
            "group_id": "smh_" + hashlib.md5(r["text"].encode("utf-8")).hexdigest()[:10],
            "is_multi_label_native": False,
        }
        for i, (_, r) in enumerate(df_samp.iterrows())
    ]

    meta = {
        "name": "Student Mental Health Counseling EN (arafatanam/Student-Mental-Health-Counseling-EN)",
        "source_url": "https://huggingface.co/datasets/arafatanam/Student-Mental-Health-Counseling-EN",
        "license": "Apache-2.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [p.name],
        "raw_records": int(len(df_raw)),
        "selected_records": int(len(rows)),
        "original_columns": list(df_raw.columns),
        "original_labels": {"student_counseling_pairs_filtered": int(len(df_cand))},
        "data_quality": "Filtered to student-specific counseling dialogues; further screened to retain help-seeking/distress expressions and exclude closing thank-you turns.",
        "relevance": "Provides authentic non-diagnostic help-seeking phrasing for Emotional Wellbeing and Counselling routing.",
        "limitations": "Translated from Vietnamese student counseling dialogues; some utterances reflect ongoing sessions rather than initial triage; mapped strictly to non-clinical support routing.",
    }
    return pd.DataFrame(rows), meta


def load_housing(limit: int = 220) -> Tuple[pd.DataFrame, Dict]:
    base = "https://huggingface.co/datasets/mteb/LearnedHandsHousingLegalBenchClassification/resolve/main/data"
    tr_p = download_file(f"{base}/train-00000-of-00001.parquet", RAW_DIR / "learned_hands_housing_train.parquet")
    te_p = download_file(f"{base}/test-00000-of-00001.parquet", RAW_DIR / "learned_hands_housing_test.parquet")
    df_raw = pd.concat([pd.read_parquet(tr_p), pd.read_parquet(te_p)], ignore_index=True)

    pos = df_raw[df_raw["label"] == 1].copy()
    housing_kw = ["apartment", "lease", "landlord", "rent", "roommate", "dorm", "hostel", "housing", "tenant", "evict", "deposit", "room", "accommodation"]
    student_housing_kw = ["dorm", "hostel", "campus", "student", "college", "university", "accommodation", "roommate"]
    student_candidates = []
    general_candidates = []
    for _, row in pos.iterrows():
        text = scrub_pii_and_whitespace(row.get("text", ""))[:420].strip()
        tl = text.lower()
        if len(text) >= 35 and any(k in tl for k in housing_kw):
            if any(sk in tl for sk in student_housing_kw):
                student_candidates.append(text)
            else:
                general_candidates.append(text)

    stu_unique = list(dict.fromkeys(student_candidates))
    gen_unique = [t for t in dict.fromkeys(general_candidates) if t not in set(stu_unique)]
    n_stu = min(115, len(stu_unique))
    n_gen = min(limit - n_stu, len(gen_unique))
    df_stu = pd.DataFrame({"text": stu_unique}).sample(n=n_stu, random_state=RANDOM_SEED)
    df_gen = pd.DataFrame({"text": gen_unique}).sample(n=n_gen, random_state=RANDOM_SEED)
    df_samp = pd.concat([df_stu, df_gen], ignore_index=True)

    rows = [
        {
            "record_id": f"housing_{i}",
            "text": r["text"],
            "labels": "Accommodation and Housing",
            "primary_label": "Accommodation and Housing",
            "source_dataset": "mteb/LearnedHandsHousingLegalBenchClassification",
            "source_url": "https://huggingface.co/datasets/mteb/LearnedHandsHousingLegalBenchClassification",
            "source_license": "CC-BY-NC-SA-4.0",
            "original_label": "housing_label=1",
            "group_id": "housing_" + hashlib.md5(r["text"].encode("utf-8")).hexdigest()[:10],
            "is_multi_label_native": False,
        }
        for i, (_, r) in enumerate(df_samp.iterrows())
    ]

    meta = {
        "name": "LearnedHands Housing Classification (LegalBench / MTEB)",
        "source_url": "https://huggingface.co/datasets/mteb/LearnedHandsHousingLegalBenchClassification",
        "license": "CC-BY-NC-SA-4.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [tr_p.name, te_p.name],
        "raw_records": int(len(df_raw)),
        "selected_records": int(len(rows)),
        "original_columns": list(df_raw.columns),
        "original_labels": df_raw["label"].value_counts().to_dict(),
        "data_quality": "Expert-annotated real housing, lease, rent, roommate, and landlord help-seeking posts (positive class label == 1).",
        "relevance": "Captures real-world accommodation, lease dispute, roommate, and housing security language.",
        "limitations": "Originates from general legal-aid housing questions rather than exclusively campus hostels; truncated to 420 chars.",
    }
    return pd.DataFrame(rows), meta


def load_career_guidance(limit: int = 240) -> Tuple[pd.DataFrame, Dict]:
    url = "https://huggingface.co/datasets/mb7419/career-guidance-reddit/resolve/main/data/train-00000-of-00001.parquet"
    p = download_file(url, RAW_DIR / "career_guidance_reddit_train.parquet")
    df_raw = pd.read_parquet(p)

    target_topics = {
        "Career Exploration and Uncertainty",
        "Interview Preparation Tips",
        "Apprenticeship for Future Engineer",
        "Software Development Career Transition",
        "Career Advancement in Data Analytics",
        "Remote Job Options and Advice",
    }
    sub = df_raw[df_raw["dominant_topic_name"].isin(target_topics)].copy()
    candidates = []
    for _, row in sub.iterrows():
        title = scrub_pii_and_whitespace(row.get("title", ""))
        qcontent = scrub_pii_and_whitespace(row.get("question_content", ""))
        combined = f"{title}. {qcontent[:220]}".strip() if qcontent else title
        if 25 <= len(combined) <= 450:
            candidates.append({"text": combined, "orig_topic": str(row.get("dominant_topic_name"))})

    df_cand = pd.DataFrame(candidates).drop_duplicates(subset=["text"])
    df_samp = df_cand.sample(n=min(limit, len(df_cand)), random_state=RANDOM_SEED)

    rows = [
        {
            "record_id": f"career_{i}",
            "text": r["text"],
            "labels": "Career and Placement Support",
            "primary_label": "Career and Placement Support",
            "source_dataset": "mb7419/career-guidance-reddit",
            "source_url": "https://huggingface.co/datasets/mb7419/career-guidance-reddit",
            "source_license": "CC-BY-4.0",
            "original_label": r["orig_topic"],
            "group_id": "career_" + hashlib.md5(r["text"].encode("utf-8")).hexdigest()[:10],
            "is_multi_label_native": False,
        }
        for i, (_, r) in enumerate(df_samp.iterrows())
    ]

    meta = {
        "name": "Career Guidance Reddit Dataset (mb7419/career-guidance-reddit)",
        "source_url": "https://huggingface.co/datasets/mb7419/career-guidance-reddit",
        "license": "CC-BY-4.0",
        "download_date": DOWNLOAD_DATE,
        "raw_files": [p.name],
        "raw_records": int(len(df_raw)),
        "selected_records": int(len(rows)),
        "original_columns": list(df_raw.columns),
        "original_labels": df_raw["dominant_topic_name"].value_counts().head(10).to_dict(),
        "data_quality": "Real career exploration, internship, job search, and interview-prep questions from public career communities.",
        "relevance": "Models authentic career confusion, placement, apprenticeship, and job-readiness help-seeking queries.",
        "limitations": "Includes both university students and early-career adults rather than exclusively campus placement seekers.",
    }
    return pd.DataFrame(rows), meta


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    print("Step 1/6: Loading University Students Complaints...")
    df_uni, m_uni = load_alaminxpro()
    print("Step 2/6: Loading College Advice Prompts...")
    df_adv, m_adv = load_college_advice_prompts()
    print("Step 3/6: Loading Academia StackExchange...")
    df_aca, m_aca = load_academia_stackexchange(limit=210)
    print("Step 4/6: Loading Personal Finance Student Aid Queries...")
    df_fin, m_fin = load_personal_finance_student(limit=210)
    print("Step 5/6: Loading Student Mental Health Counseling...")
    df_mh, m_mh = load_student_mental_health(limit=240)
    print("Step 6/6: Loading Housing & Career Guidance Corpora...")
    df_hou, m_hou = load_housing(limit=230)
    df_car, m_car = load_career_guidance(limit=240)

    unified = pd.concat([df_uni, df_adv, df_aca, df_fin, df_mh, df_hou, df_car], ignore_index=True)
    # Deduplicate exact normalized text while preserving multi-label rows from university complaints first
    unified["norm_key"] = unified["text"].str.lower().str.strip()
    unified = unified.drop_duplicates(subset=["norm_key"]).drop(columns=["norm_key"]).reset_index(drop=True)

    out_csv = PROCESSED_DIR / "unified_support_corpus.csv"
    unified.to_csv(out_csv, index=False, encoding="utf-8")

    # Compute label distribution across all multi-label assignments
    label_counts: Dict[str, int] = {cat: 0 for cat in TARGET_CATEGORIES}
    for lab_str in unified["labels"]:
        for lab in str(lab_str).split("|"):
            if lab in label_counts:
                label_counts[lab] += 1

    manifest = {
        "project": "UniGuide AI",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "random_seed": RANDOM_SEED,
        "processed_corpus_path": "data/processed/unified_support_corpus.csv",
        "total_processed_records": int(len(unified)),
        "multi_label_records": int((unified["labels"].str.contains(r"\|", regex=True)).sum()),
        "supported_categories": TARGET_CATEGORIES,
        "category_distribution": label_counts,
        "primary_category_distribution": unified["primary_label"].value_counts().to_dict(),
        "source_datasets": [m_uni, m_adv, m_aca, m_fin, m_mh, m_hou, m_car],
        "unsupported_categories_note": (
            "Accessibility and Disability Support and Social Connection and Student Belonging are included in the "
            "12-department directory and manual UI selectors, NOT as trained ML classes, because no sufficiently large, "
            "cleanly labeled real-world student support corpus was available for them."
        ),
    }

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nSaved unified corpus: {out_csv} ({len(unified)} rows)")
    print("Category distribution:", label_counts)
    print(f"Manifest saved: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
