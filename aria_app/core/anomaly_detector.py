"""
ARIA Anomaly Detector
─────────────────────
Rule-based + NLP anomaly and flag detection.
Each rule produces flags at INFO / WARNING / CRITICAL levels.
"""

from __future__ import annotations

import re
from typing import Any

from config.domain_vocab import ACRONYMS, SAFETY_KEYWORDS
from config.settings import BASELINE_DEVIATION_THRESHOLD


def detect(text: str, session_segments: list[dict]) -> list[dict]:
    """
    Detect anomalies and produce diagnostic flags.

    Rules
    -----
    1. Safety keyword match → CRITICAL flag
    2. Value outside ±20% of session baseline → WARNING flag
    3. Contradictory readings (same component, opposing values) → WARNING
    4. Unknown acronym not in domain vocabulary → INFO flag

    Parameters
    ----------
    text : str
        Cleaned transcript text.
    session_segments : list[dict]
        Previously analyzed segments in this session.

    Returns
    -------
    list[dict]
        List of flag dicts: {"level": str, "rule": str, "message": str}
    """
    flags: list[dict] = []

    if not text or not text.strip():
        return flags

    text_lower = text.lower()

    # ── Rule 1: Safety Keyword Match → CRITICAL ────────────────────
    matched_safety = _check_safety_keywords(text_lower)
    for kw in matched_safety:
        flags.append({
            "level": "CRITICAL",
            "rule": "SAFETY_KEYWORD",
            "message": f"Safety keyword detected: '{kw}'",
        })

    # ── Rule 2: Baseline Deviation → WARNING ───────────────────────
    deviation_flags = _check_baseline_deviation(text, session_segments)
    flags.extend(deviation_flags)

    # ── Rule 3: Contradictory Readings → WARNING ───────────────────
    contradiction_flags = _check_contradictions(text, session_segments)
    flags.extend(contradiction_flags)

    # ── Rule 4: Unknown Acronym → INFO ─────────────────────────────
    unknown_acronyms = _check_unknown_acronyms(text)
    for acr in unknown_acronyms:
        flags.append({
            "level": "INFO",
            "rule": "UNKNOWN_ACRONYM",
            "message": f"Unknown acronym detected: '{acr}' — not in domain vocabulary",
        })

    return flags


def _check_safety_keywords(text_lower: str) -> list[str]:
    """Find safety keywords present in the text."""
    matched = []
    for kw in SAFETY_KEYWORDS:
        if kw.lower() in text_lower:
            # Avoid duplicate sub-matches (e.g., "failure" inside "critical failure")
            if not any(kw.lower() in m.lower() and kw != m for m in matched):
                matched.append(kw)
    # Deduplicate: keep only the longest matches
    final = []
    for kw in sorted(matched, key=len, reverse=True):
        if not any(kw.lower() in f.lower() and kw != f for f in final):
            final.append(kw)
    return final


def _check_baseline_deviation(
    text: str,
    session_segments: list[dict],
) -> list[dict]:
    """
    Check if numeric values deviate more than ±20% from session baseline.
    Baseline = average of previously seen values for the same unit.
    """
    flags = []
    if not session_segments:
        return flags

    # Build baseline: unit → list of float values from previous segments
    baseline: dict[str, list[float]] = {}
    for seg in session_segments:
        entities = seg.get("entities", {})
        seg_values = entities.get("values", [])
        seg_units = entities.get("units", [])
        for v, u in zip(seg_values, seg_units):
            try:
                baseline.setdefault(u, []).append(float(v))
            except (ValueError, TypeError):
                continue

    # Extract current values
    measurement_re = re.compile(
        r"(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*(\w+)"
    )
    for match in measurement_re.finditer(text):
        try:
            val = float(match.group(1))
            unit = match.group(2)
        except (ValueError, TypeError):
            continue

        if unit in baseline and baseline[unit]:
            avg = sum(baseline[unit]) / len(baseline[unit])
            if avg != 0:
                deviation = abs(val - avg) / abs(avg)
                if deviation > BASELINE_DEVIATION_THRESHOLD:
                    flags.append({
                        "level": "WARNING",
                        "rule": "BASELINE_DEVIATION",
                        "message": (
                            f"Value {val} {unit} deviates "
                            f"{deviation:.0%} from session baseline "
                            f"(avg: {avg:.2f} {unit})"
                        ),
                    })

    return flags


def _check_contradictions(
    text: str,
    session_segments: list[dict],
) -> list[dict]:
    """
    Check for contradictory readings — same component with opposing values.
    E.g., "stable" vs "unstable" for the same component.
    """
    flags = []
    if not session_segments:
        return flags

    text_lower = text.lower()

    # Extract components mentioned in current text
    current_components = set()
    for seg in session_segments:
        entities = seg.get("entities", {})
        for comp in entities.get("components", []):
            if comp.lower() in text_lower:
                current_components.add(comp)

    # Look for state contradictions
    contradiction_pairs = [
        ("stable", "unstable"),
        ("increasing", "decreasing"),
        ("normal", "abnormal"),
        ("active", "inactive"),
        ("online", "offline"),
        ("nominal", "off-nominal"),
        ("within range", "out of range"),
        ("operational", "non-operational"),
    ]

    for comp in current_components:
        for pos, neg in contradiction_pairs:
            # Check if current text says one thing...
            current_has_pos = pos in text_lower
            current_has_neg = neg in text_lower

            if current_has_pos or current_has_neg:
                # ...and a previous segment says the opposite
                for seg in session_segments:
                    prev_text = seg.get("corrected_transcript", "").lower()
                    if comp.lower() not in prev_text:
                        continue
                    prev_has_pos = pos in prev_text
                    prev_has_neg = neg in prev_text

                    if (current_has_pos and prev_has_neg) or (current_has_neg and prev_has_pos):
                        flags.append({
                            "level": "WARNING",
                            "rule": "CONTRADICTORY_READING",
                            "message": (
                                f"Contradictory reading for '{comp}': "
                                f"current says '{pos if current_has_pos else neg}' "
                                f"but previous segment indicated "
                                f"'{neg if current_has_pos else pos}'"
                            ),
                        })
                        break  # One flag per component per pair

    return flags


def _check_unknown_acronyms(text: str) -> list[str]:
    """
    Find uppercase acronyms (2-6 chars) not in domain vocabulary.
    """
    known = set(ACRONYMS.keys())
    # Common English words that look like acronyms
    common_skip = {
        "I", "A", "AN", "AM", "AS", "AT", "BE", "BY", "DO",
        "GO", "HE", "IF", "IN", "IS", "IT", "ME", "MY", "NO",
        "OF", "ON", "OR", "SO", "TO", "UP", "US", "WE",
        "THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL",
        "HER", "WAS", "ONE", "OUR", "OUT", "HAS", "HIS", "HOW",
        "ITS", "MAY", "NEW", "NOW", "OLD", "SEE", "WAY", "WHO",
        "DID", "GET", "HAS", "HIM", "LET", "SAY", "SHE", "TOO",
        "USE", "ARIA", "STT", "NLP", "AI", "OK",
    }

    acronym_re = re.compile(r"\b([A-Z]{2,6})\b")
    found = set()
    for match in acronym_re.finditer(text):
        acr = match.group(1)
        if acr not in known and acr not in common_skip:
            found.add(acr)

    return sorted(found)
