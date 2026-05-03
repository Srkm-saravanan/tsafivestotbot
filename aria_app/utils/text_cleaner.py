"""
ARIA Text Cleaner
─────────────────
Normalize STT noise: filler words, repeated tokens, acronym expansion,
and uncertain segment tagging.
"""

from __future__ import annotations

import re
from config.domain_vocab import ACRONYMS
from config.settings import FILLER_WORDS


def clean(raw_text: str) -> str:
    """
    Clean and normalize raw STT transcript text.

    Pipeline:
        1. Remove filler words
        2. Collapse repeated tokens
        3. Expand known acronyms
        4. Tag uncertain segments
        5. Normalize whitespace

    Parameters
    ----------
    raw_text : str
        Raw transcript from STT engine.

    Returns
    -------
    str
        Cleaned transcript.
    """
    if not raw_text or not raw_text.strip():
        return ""

    text = raw_text.strip()

    # Step 1 — Remove filler words (case-insensitive, whole word/phrase)
    for filler in sorted(FILLER_WORDS, key=len, reverse=True):
        pattern = re.compile(
            r"\b" + re.escape(filler) + r"\b",
            re.IGNORECASE,
        )
        text = pattern.sub("", text)

    # Step 2 — Collapse repeated tokens (e.g., "the the the" → "the")
    text = re.sub(r"\b(\w+)(\s+\1){2,}\b", r"\1", text, flags=re.IGNORECASE)
    text = re.sub(r"\b(\w+)\s+\1\b", r"\1", text, flags=re.IGNORECASE)

    # Step 3 — Expand known acronyms (uppercase match → expansion in parentheses)
    for acronym, expansion in ACRONYMS.items():
        pattern = re.compile(r"\b" + re.escape(acronym) + r"\b")
        replacement = f"{acronym} ({expansion})"
        # Only expand first occurrence to keep readability
        text = pattern.sub(replacement, text, count=1)

    # Step 4 — Tag uncertain segments
    # Mark segments surrounded by hesitation cues
    text = _tag_uncertain_segments(text)

    # Step 5 — Normalize whitespace
    text = re.sub(r"\s{2,}", " ", text).strip()
    # Fix punctuation spacing
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    # Ensure sentence starts with uppercase
    text = _capitalize_sentences(text)

    return text


def _tag_uncertain_segments(text: str) -> str:
    """
    Identify fragments that appear uncertain and wrap them
    with [UNCERTAIN: ...] tags.
    """
    # Pattern: text surrounded by question marks or ending in trailing off
    uncertain_patterns = [
        # "...something something..."
        (r"\.{3,}\s*([^.]{5,50}?)\s*\.{3,}", r"[UNCERTAIN: \1]"),
        # "maybe X" or "possibly X" or "I think X"
        (
            r"\b(maybe|possibly|perhaps|I think|not sure|unclear)\s+(.{5,60}?)[.,;]",
            r"[UNCERTAIN: \1 \2].",
        ),
    ]
    for pattern, repl in uncertain_patterns:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
    return text


def _capitalize_sentences(text: str) -> str:
    """Capitalize the first letter of each sentence."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    capitalized = []
    for s in sentences:
        if s:
            capitalized.append(s[0].upper() + s[1:] if len(s) > 1 else s.upper())
    return " ".join(capitalized)
