"""
ARIA [QUERY] Tab
────────────────
Natural language search over session segments.
"""

from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from core.query_handler import search
from ui.components import (
    category_tag,
    confidence_badge,
    empty_state,
    flag_badge,
    section_divider,
)
from utils import session_state as state


def render():
    """Render the QUERY tab."""
    section_divider("Search Session History")

    segments = state.get_segments()

    if not segments:
        empty_state(
            "🔍",
            "No segments to search. Analyze some transcripts first in the Transcribe or Audio tab."
        )
        return

    # Search input
    query = st.text_input(
        "Natural language query",
        placeholder="e.g., 'What were the thrust vector readings?' or 'anomalies detected'",
        key="query_input",
    )

    col1, col2 = st.columns([3, 1])
    with col2:
        top_n = st.number_input(
            "Max results",
            min_value=1,
            max_value=50,
            value=10,
            key="query_top_n",
        )

    if st.button("🔎 Search", use_container_width=True, key="btn_search"):
        if not query or not query.strip():
            st.warning("⚠️ Please enter a search query.")
            return

        with st.spinner("Searching session history…"):
            results = search(query.strip(), segments, top_n=top_n)

        # Log query
        state.add_query({
            "query": query.strip(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "result_count": len(results),
        })

        if not results:
            st.info("No matching segments found for your query.")
            return

        section_divider(f"Results ({len(results)} matches)")

        for i, res in enumerate(results, 1):
            relevance = res.get("relevance_score", 0)
            match_type = res.get("match_type", "keyword")
            matched_terms = res.get("matched_terms", [])
            conf = res.get("confidence_score", 0)
            category = res.get("category", "observation")
            timestamp = res.get("timestamp", "")[:19]
            summary = res.get("summary", "")
            corrected = res.get("corrected_transcript", "")
            flags = res.get("flags", [])

            # Highlight matched terms in corrected text
            highlighted = corrected
            for term in matched_terms:
                import re
                highlighted = re.sub(
                    rf"(?i)\b({re.escape(term)})\b",
                    r'<span class="aria-highlight">\1</span>',
                    highlighted,
                )

            card_html = f"""
            <div class="aria-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="font-family:var(--font-mono); font-weight:700; color:var(--accent); font-size:0.85rem;">#{i}</span>
                        {category_tag(category)}
                        {confidence_badge(conf)}
                    </div>
                    <div style="display:flex; align-items:center; gap:12px;">
                        <span class="aria-badge aria-badge-blue">⚡ {relevance:.0%} relevance</span>
                        <span style="font-size:0.72rem; color:var(--text-muted); font-family:var(--font-mono);">{match_type}</span>
                    </div>
                </div>
                <div style="font-size:0.78rem; color:var(--text-muted); margin-bottom:8px;">🕐 {timestamp}</div>
                <div style="font-size:0.88rem; color:var(--text-primary); line-height:1.7; font-family:var(--font-mono);">
                    {highlighted}
                </div>
            """

            if flags:
                card_html += '<div style="margin-top:10px;">'
                for f in flags:
                    card_html += flag_badge(f.get("level", "INFO"), f.get("message", ""))
                card_html += "</div>"

            card_html += "</div>"
            st.markdown(card_html, unsafe_allow_html=True)

    # Show query history
    query_history = state.get_query_history()
    if query_history:
        section_divider("Query History")
        for qh in reversed(query_history[-10:]):
            st.markdown(
                f'<div style="font-size:0.8rem; color:var(--text-muted); padding:4px 0; font-family:var(--font-mono);">'
                f'🔍 "{qh.get("query", "")}" → {qh.get("result_count", 0)} results '
                f'({qh.get("timestamp", "")[:19]})</div>',
                unsafe_allow_html=True,
            )
