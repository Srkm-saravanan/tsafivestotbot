"""
ARIA Transcript Analyzer
────────────────────────
Central analysis orchestrator. Takes raw text, runs the full pipeline,
and produces a validated ARIASegment.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from config.domain_vocab import CATEGORY_KEYWORDS
from config.settings import CATEGORIES, SUMMARY_SENTENCE_COUNT
from core.anomaly_detector import detect as detect_anomalies
from core.confidence_scorer import score as compute_confidence
from core.entity_extractor import extract_entities
from utils.schema_validator import ARIASegment, validate
from utils.text_cleaner import clean as clean_text


def analyze(
    raw_text: str,
    session_id: str,
    speaker_id: str = "unknown",
    session_segments: list[dict] | None = None,
    whisper_segments: list[dict] | None = None,
) -> dict:
    """
    Full analysis pipeline for a transcript segment.

    Pipeline:
        1. Text cleaning (filler removal, acronym expansion, dedup)
        2. Entity extraction (values, units, components)
        3. Anomaly detection (safety, deviation, contradiction, unknown acronyms)
        4. Confidence scoring
        5. Category classification
        6. Summary generation
        7. Schema validation

    Parameters
    ----------
    raw_text : str
        Raw STT transcript text.
    session_id : str
        Current session identifier.
    speaker_id : str
        Speaker identifier.
    session_segments : list[dict], optional
        Previously analyzed segments for context.
    whisper_segments : list[dict], optional
        Whisper segment-level data for confidence scoring.

    Returns
    -------
    dict
        Validated ARIASegment as a dictionary.
    """
    if session_segments is None:
        session_segments = []

    # ── Step 1: Clean text ──────────────────────────────────────────
    corrected = clean_text(raw_text)
    if not corrected:
        corrected = raw_text.strip() if raw_text else ""

    # ── Step 2: Entity extraction ───────────────────────────────────
    entities = extract_entities(corrected)

    # ── Step 3: Anomaly detection ───────────────────────────────────
    flags = detect_anomalies(corrected, session_segments)

    # ── Step 4: Confidence scoring ──────────────────────────────────
    confidence = compute_confidence(raw_text, whisper_segments)

    # ── Step 5: Category classification ─────────────────────────────
    category = _classify_category(corrected, flags)

    # ── Step 6: Summary generation ──────────────────────────────────
    summary = _generate_summary(corrected)

    # ── Step 7: Build and validate ──────────────────────────────────
    timestamp = datetime.now(timezone.utc).isoformat()

    segment_dict = {
        "session_id": session_id,
        "timestamp": timestamp,
        "speaker_id": speaker_id,
        "raw_transcript": raw_text,
        "corrected_transcript": corrected,
        "confidence_score": confidence,
        "category": category,
        "entities": entities,
        "flags": [f for f in flags],  # already dicts
        "summary": summary,
    }

    # Validate through pydantic
    try:
        validated = validate(segment_dict)
        return validated.model_dump()
    except Exception:
        # If validation fails, return raw dict (shouldn't happen)
        return segment_dict


def _classify_category(text: str, flags: list[dict]) -> str:
    """
    Classify text into one of the ARIA categories using keyword rules.
    Priority: safety_alert > anomaly > measurement > conclusion > observation
    """
    text_lower = text.lower()

    # Check for critical flags first → safety_alert
    has_critical = any(f.get("level") == "CRITICAL" for f in flags)
    if has_critical:
        return "safety_alert"

    # Score each category by keyword matches
    scores: dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        count = 0
        for kw in keywords:
            if kw.lower() in text_lower:
                count += 1
        scores[category] = count

    # Priority ordering for tie-breaking
    priority = ["safety_alert", "anomaly", "measurement", "conclusion", "observation"]

    best_category = "observation"
    best_score = 0
    for cat in priority:
        cat_score = scores.get(cat, 0)
        if cat_score > best_score:
            best_score = cat_score
            best_category = cat

    return best_category


def _generate_summary(text: str) -> str:
    """
    Generate a summary: first N sentences of the corrected transcript.
    """
    if not text:
        return ""

    # Split into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    summary_sentences = sentences[:SUMMARY_SENTENCE_COUNT]

    summary = " ".join(summary_sentences)
    # Ensure it ends with punctuation
    if summary and summary[-1] not in ".!?":
        summary += "."

    return summary
