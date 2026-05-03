"""
ARIA Confidence Scorer
──────────────────────
Heuristic confidence scoring of transcription quality.
Produces a float score in [0.0, 1.0].
"""

from __future__ import annotations

import re
from typing import Any

from config.settings import FILLER_WORDS


def score(text: str, whisper_segment_data: list[dict] | None = None) -> float:
    """
    Compute a confidence score for the transcription quality.

    Factors
    -------
    1. Word repetition rate (lower is better)
    2. Filler word density (lower is better)
    3. OOV / unusual token count
    4. Whisper avg log-probability (if available)
    5. Sentence coherence via length heuristics

    Parameters
    ----------
    text : str
        Cleaned transcript text.
    whisper_segment_data : list[dict], optional
        Whisper segment-level data with avg_logprob fields.

    Returns
    -------
    float
        Confidence score between 0.0 and 1.0.
    """
    if not text or not text.strip():
        return 0.0

    scores: list[tuple[float, float]] = []  # (score, weight)

    # ── Factor 1: Word Repetition Rate ──────────────────────────────
    rep_score = _word_repetition_score(text)
    scores.append((rep_score, 0.20))

    # ── Factor 2: Filler Word Density ───────────────────────────────
    filler_score = _filler_density_score(text)
    scores.append((filler_score, 0.15))

    # ── Factor 3: OOV / Unusual Token Count ─────────────────────────
    oov_score = _oov_score(text)
    scores.append((oov_score, 0.15))

    # ── Factor 4: Whisper Log-Probability ───────────────────────────
    if whisper_segment_data:
        logprob_score = _whisper_logprob_score(whisper_segment_data)
        scores.append((logprob_score, 0.30))
    else:
        # Without whisper data, redistribute weight
        scores.append((0.7, 0.10))  # neutral assumption

    # ── Factor 5: Sentence Coherence ────────────────────────────────
    coherence_score = _sentence_coherence_score(text)
    scores.append((coherence_score, 0.20))

    # ── Weighted Average ────────────────────────────────────────────
    total_weight = sum(w for _, w in scores)
    if total_weight == 0:
        return 0.5

    weighted_sum = sum(s * w for s, w in scores)
    final = weighted_sum / total_weight

    return round(max(0.0, min(1.0, final)), 3)


def _word_repetition_score(text: str) -> float:
    """
    Score based on word repetition — fewer consecutive repeats = higher score.
    """
    words = text.lower().split()
    if len(words) < 2:
        return 0.8

    repeat_count = 0
    for i in range(1, len(words)):
        if words[i] == words[i - 1]:
            repeat_count += 1

    ratio = repeat_count / len(words)
    # ratio 0 = perfect (1.0), ratio 0.3+ = very bad (0.0)
    return max(0.0, 1.0 - (ratio * 3.33))


def _filler_density_score(text: str) -> float:
    """
    Score based on filler word density — fewer fillers = higher score.
    """
    text_lower = text.lower()
    words = text_lower.split()
    if not words:
        return 0.5

    filler_count = 0
    for filler in FILLER_WORDS:
        filler_count += text_lower.count(filler.lower())

    density = filler_count / len(words)
    # density 0 = perfect (1.0), density 0.2+ = very bad (0.0)
    return max(0.0, 1.0 - (density * 5.0))


def _oov_score(text: str) -> float:
    """
    Score based on unusual tokens — non-dictionary-like tokens.
    Uses heuristic: tokens with unusual character patterns.
    """
    words = text.split()
    if not words:
        return 0.5

    unusual_count = 0
    for word in words:
        clean_word = re.sub(r"[^\w]", "", word)
        if not clean_word:
            continue
        # Heuristic: very short tokens, all-consonant, excessive punctuation
        if len(clean_word) == 1 and clean_word.lower() not in {"a", "i"}:
            unusual_count += 1
        elif re.match(r"^[^aeiouAEIOU]+$", clean_word) and len(clean_word) > 3:
            unusual_count += 1
        elif len(re.findall(r"[^\w\s]", word)) > 2:
            unusual_count += 1

    ratio = unusual_count / len(words)
    return max(0.0, 1.0 - (ratio * 5.0))


def _whisper_logprob_score(segments: list[dict]) -> float:
    """
    Convert Whisper average log-probability to a 0-1 score.
    avg_logprob typically ranges from -1.0 (poor) to 0.0 (perfect).
    """
    if not segments:
        return 0.5

    logprobs = []
    for seg in segments:
        lp = seg.get("avg_logprob")
        if lp is not None:
            logprobs.append(lp)

    if not logprobs:
        return 0.5

    avg_lp = sum(logprobs) / len(logprobs)
    # Map: -1.0 → 0.0, -0.5 → 0.5, 0.0 → 1.0
    return max(0.0, min(1.0, avg_lp + 1.0))


def _sentence_coherence_score(text: str) -> float:
    """
    Simple coherence heuristic based on sentence structure.
    Well-formed sentences tend to be 5-30 words.
    """
    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return 0.3

    good_count = 0
    for sent in sentences:
        word_count = len(sent.split())
        # Ideal sentence length: 5-30 words
        if 3 <= word_count <= 40:
            good_count += 1
        elif word_count > 40:
            good_count += 0.5  # overly long but still somewhat coherent

    ratio = good_count / len(sentences)
    return min(1.0, ratio)
