"""Stage-1 NLP preprocessing, semantic cue extraction, and context disambiguation.

Runs BEFORE Stage-2 Scikit-learn classification so personal/emotional concerns
(such as relationship breakups, "my ex", heartbreak, or loneliness) are understood
at the linguistic/phrase level rather than misrouted by out-of-vocabulary
character n-grams (e.g., "ex" matching "exam" or "break" matching "semester break").
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from ml.preprocess import (
    NEGATION_KEEP,
    NEGATION_PRESERVING_STOP_WORDS,
    normalize_text,
    scrub_pii,
)

RELATIONSHIP_PATTERNS = re.compile(
    r"\bb(?:r(?:ea|ae)|erea)k\s*ups?\b|"
    r"\bbreak(?:ing)?\s+up\b|"
    r"\bbroke\s+up\b|"
    r"\bmy\s+ex\b|"
    r"\bex[\s-]?(?:boyfriend|girlfriend|partner|bf|gf|husband|wife)\b|"
    r"\b(?:with|over|from|miss(?:ing)?|about|for)\s+(?:my\s+|an?\s+)?ex\b|"
    r"\brelationship\s+(?:ended|issues?|problems?|trouble|struggle|heartbreak)\b|"
    r"\bheart\s*brok(?:e|en)\b|\bheart\s*break\b|"
    r"\bdumped\s+me\b|\bcheated\s+on\s+me\b|\btoxic\s+relationship\b|"
    r"\bgetting\s+over\s+(?:someone|him|her|my\s+ex)\b"
)

EMOTIONAL_DISTRESS_PATTERNS = re.compile(
    r"\b(?:panic\s+attacks?|depress(?:ed|ion)|anxious|anxiety|overwhelmed|"
    r"lonely|loneliness|homesick|homesickness|grief|grieving|bereavement|"
    r"burnout|burnt\s+out|crying|hopeless|mentally\s+exhausted|emotionally\s+drained|"
    r"trauma|bullied|bullying)\b"
)

DOMAIN_CONTEXT_PATTERNS: Dict[str, re.Pattern[str]] = {
    "Academic Support": re.compile(
        r"\b(?:classes|class|coursework|courses?|lectures?|assignments?|exams?|examination|"
        r"midterms?|finals?|grades?|gpa|cgpa|studying|studies|study|academics?|deadlines?|"
        r"homework|syllabus|thesis|dissertation|professor|lecturer|faculty|lab|labs|semester|"
        r"failing|fail\s+(?:a\s+)?(?:class|course|exam))\b"
    ),
    "Financial Assistance": re.compile(
        r"\b(?:tuition|fees?|scholarship|bursary|loans?|stipend|arrears|afford|financial|"
        r"money|bkash|nagad|installment|hardship\s+fund|payment)\b"
    ),
    "Accommodation and Housing": re.compile(
        r"\b(?:hostel|dorm|dormitory|roommate|flatmate|landlord|lease|evict(?:ed|ion)?|"
        r"accommodation|housing|room\s+transfer|warden)\b"
    ),
    "Career and Placement Support": re.compile(
        r"\b(?:internships?|placements?|resume|cv|interviews?|careers?|jobs?|employer|recruiter|portfolio)\b"
    ),
    "Administrative and Campus Support": re.compile(
        r"\b(?:transcript|id\s+card|wifi|wi\s*fi|portal|enrolment|enrollment|visa|timetable|"
        r"registration|certificate|elevator|parking)\b"
    ),
}


def run_nlp_stage(raw_text: str) -> Dict[str, Any]:
    """Execute Stage-1 NLP normalization, token/negation extraction, and semantic cues."""
    sanitized_text = scrub_pii(raw_text or "")
    normalized_text = normalize_text(sanitized_text)
    tokens = normalized_text.split()
    negations = [tok for tok in tokens if tok in NEGATION_KEEP]
    content_tokens = [
        tok for tok in tokens
        if tok not in NEGATION_KEEP and tok not in NEGATION_PRESERVING_STOP_WORDS
    ]

    relationship_matches = [
        m.group(0).strip() for m in RELATIONSHIP_PATTERNS.finditer(normalized_text)
    ]
    distress_matches = [
        m.group(0).strip() for m in EMOTIONAL_DISTRESS_PATTERNS.finditer(normalized_text)
    ]
    emotional_cues = list(dict.fromkeys(relationship_matches + distress_matches))

    explicit_domains: Dict[str, List[str]] = {}
    for domain, pattern in DOMAIN_CONTEXT_PATTERNS.items():
        hits = list(dict.fromkeys(m.group(0).strip() for m in pattern.finditer(normalized_text)))
        if hits:
            explicit_domains[domain] = hits

    detected_intents: List[str] = []
    if emotional_cues:
        detected_intents.append("Emotional Wellbeing and Counselling")
    for domain in explicit_domains:
        if domain not in detected_intents:
            detected_intents.append(domain)

    disambiguation_note = None
    if relationship_matches:
        disambiguation_note = (
            "Stage-1 NLP detected relationship/personal distress context "
            f"({', '.join(repr(m) for m in relationship_matches[:3])})."
        )
    elif distress_matches:
        disambiguation_note = (
            "Stage-1 NLP detected emotional wellbeing cues "
            f"({', '.join(repr(m) for m in distress_matches[:3])})."
        )

    return {
        "sanitized_text": sanitized_text,
        "clean_text": normalized_text,
        "tokens": tokens,
        "content_tokens": content_tokens,
        "negations": negations,
        "relationship_matches": list(dict.fromkeys(relationship_matches)),
        "distress_matches": list(dict.fromkeys(distress_matches)),
        "emotional_cues": emotional_cues,
        "explicit_domains": explicit_domains,
        "detected_intents": detected_intents,
        "disambiguation_note": disambiguation_note,
    }
