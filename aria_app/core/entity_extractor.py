"""
ARIA Entity Extractor
─────────────────────
Extract values, units, and components from transcript text
using spaCy NER + regex patterns + domain vocabulary cross-reference.
"""

from __future__ import annotations

import re
from typing import Any

import spacy
import streamlit as st

from config.domain_vocab import COMPONENT_NAMES, MEASUREMENT_UNITS


@st.cache_resource(show_spinner=False)
def _load_spacy_model():
    """Load spaCy English model, cached."""
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        from spacy.cli import download
        download("en_core_web_sm")
        return spacy.load("en_core_web_sm")


# ── Regex Patterns ──────────────────────────────────────────────────────

# Build a regex alternation for known units
_UNIT_PATTERN_PARTS = sorted(
    [re.escape(u) for u in MEASUREMENT_UNITS],
    key=len,
    reverse=True,
)
_UNITS_RE = "|".join(_UNIT_PATTERN_PARTS)

# Match numeric value + optional space + unit
# e.g., "0.75 Newtons", "9.8 GHz", "-12.5 dB", "3e8 m"
_MEASUREMENT_RE = re.compile(
    rf"(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*({_UNITS_RE})\b",
    re.IGNORECASE,
)

# Match standalone numeric values (not already part of a measurement)
_NUMERIC_RE = re.compile(
    r"(?<!\w)(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?!\s*(?:" + _UNITS_RE + r"))\b",
    re.IGNORECASE,
)

# Pre-compile component patterns (case-insensitive)
_COMPONENT_PATTERNS = [
    (re.compile(re.escape(comp), re.IGNORECASE), comp)
    for comp in sorted(COMPONENT_NAMES, key=len, reverse=True)
]


def extract_entities(text: str) -> dict[str, list[str]]:
    """
    Extract structured entities from transcript text.

    Parameters
    ----------
    text : str
        Cleaned or raw transcript text.

    Returns
    -------
    dict
        {
            "values": ["0.75", "9.8", ...],
            "units": ["Newtons", "GHz", ...],
            "components": ["inertial dampener", ...],
        }
    """
    if not text or not text.strip():
        return {"values": [], "units": [], "components": []}

    values: list[str] = []
    units: list[str] = []
    components: list[str] = []

    # ── Regex: Measurement extraction ───────────────────────────────
    for match in _MEASUREMENT_RE.finditer(text):
        val = match.group(1)
        unit = match.group(2)
        if val not in values:
            values.append(val)
        if unit not in units:
            units.append(unit)

    # ── Regex: Component matching ───────────────────────────────────
    for pattern, comp_name in _COMPONENT_PATTERNS:
        if pattern.search(text):
            if comp_name not in components:
                components.append(comp_name)

    # ── spaCy NER: Additional entities ──────────────────────────────
    nlp = _load_spacy_model()
    doc = nlp(text)

    for ent in doc.ents:
        if ent.label_ in ("QUANTITY", "CARDINAL", "MONEY", "PERCENT"):
            # Try to extract numeric value
            num_match = re.search(r"-?\d+(?:\.\d+)?", ent.text)
            if num_match:
                val = num_match.group()
                if val not in values:
                    values.append(val)
        elif ent.label_ in ("ORG", "PRODUCT", "FAC"):
            # Potential component reference
            ent_lower = ent.text.lower().strip()
            for _, comp_name in _COMPONENT_PATTERNS:
                if comp_name.lower() in ent_lower or ent_lower in comp_name.lower():
                    if comp_name not in components:
                        components.append(comp_name)
                    break

    return {
        "values": values,
        "units": units,
        "components": components,
    }


def get_spacy_doc(text: str):
    """Get a spaCy Doc object for the given text."""
    nlp = _load_spacy_model()
    return nlp(text)
