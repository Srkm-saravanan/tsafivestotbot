"""
ARIA Query Handler
──────────────────
Keyword + semantic search over session history.
Returns matching ARIASegments with relevance scoring.
"""

from __future__ import annotations

import re
from typing import Any

from config.settings import MAX_QUERY_RESULTS


def search(
    query: str,
    session_segments: list[dict],
    top_n: int | None = None,
) -> list[dict]:
    """
    Search session segments using keyword + semantic matching.

    Method 1: Keyword search over corrected_transcript fields
    Method 2: spaCy similarity scoring for semantic matching

    Parameters
    ----------
    query : str
        Natural language search query.
    session_segments : list[dict]
        All analyzed segments in the current session.
    top_n : int, optional
        Maximum results to return.

    Returns
    -------
    list[dict]
        Matching segments with added 'relevance_score' and 'match_type' fields.
    """
    if not query or not query.strip() or not session_segments:
        return []

    max_results = top_n or MAX_QUERY_RESULTS
    query_lower = query.lower().strip()
    query_terms = set(query_lower.split())

    results: list[dict] = []

    for seg in session_segments:
        transcript = seg.get("corrected_transcript", "")
        transcript_lower = transcript.lower()

        # ── Method 1: Keyword Search ────────────────────────────────
        keyword_score = _keyword_score(query_lower, query_terms, transcript_lower)

        # ── Method 2: Semantic Similarity ───────────────────────────
        semantic_score = _semantic_score(query, transcript)

        # Combine scores (weighted)
        combined = (keyword_score * 0.6) + (semantic_score * 0.4)

        if combined > 0.05:  # minimum threshold
            result = dict(seg)
            result["relevance_score"] = round(combined, 3)
            result["match_type"] = _determine_match_type(keyword_score, semantic_score)
            result["matched_terms"] = _find_matched_terms(query_terms, transcript_lower)
            results.append(result)

    # Sort by relevance
    results.sort(key=lambda x: x["relevance_score"], reverse=True)

    return results[:max_results]


def _keyword_score(
    query_lower: str,
    query_terms: set[str],
    transcript_lower: str,
) -> float:
    """
    Compute keyword match score.
    Exact phrase match → high score.
    Individual term matches → proportional score.
    """
    if not query_terms:
        return 0.0

    score = 0.0

    # Exact phrase match bonus
    if query_lower in transcript_lower:
        score += 0.5

    # Individual term coverage
    matched = sum(1 for t in query_terms if t in transcript_lower)
    term_coverage = matched / len(query_terms) if query_terms else 0
    score += term_coverage * 0.5

    return min(1.0, score)


def _semantic_score(query: str, transcript: str) -> float:
    """
    Compute semantic similarity using spaCy doc.similarity().
    Falls back to 0.0 if spaCy is unavailable.
    """
    if not query.strip() or not transcript.strip():
        return 0.0

    try:
        from core.entity_extractor import get_spacy_doc
        query_doc = get_spacy_doc(query)
        transcript_doc = get_spacy_doc(transcript[:500])  # limit length
        similarity = query_doc.similarity(transcript_doc)
        return max(0.0, min(1.0, similarity))
    except Exception:
        return 0.0


def _determine_match_type(keyword_score: float, semantic_score: float) -> str:
    """Determine the primary match type."""
    if keyword_score > 0.3 and semantic_score > 0.3:
        return "keyword+semantic"
    elif keyword_score > semantic_score:
        return "keyword"
    else:
        return "semantic"


def _find_matched_terms(query_terms: set[str], transcript_lower: str) -> list[str]:
    """Find which query terms matched in the transcript."""
    return [t for t in query_terms if t in transcript_lower]
