"""
ARIA [REPORTS] Tab
──────────────────
Session logs, stats, and download options.
"""

from __future__ import annotations

import streamlit as st

from core.report_builder import (
    build_csv_report,
    build_html_report,
    build_json_report,
    compute_stats,
    get_segments_dataframe,
)
from ui.components import empty_state, section_divider, stat_card
from utils import session_state as state


def render():
    """Render the REPORTS tab."""
    segments = state.get_segments()

    if not segments:
        empty_state(
            "📊",
            "No data to report. Analyze some transcripts first."
        )
        return

    # ── Session Statistics ──────────────────────────────────────────
    section_divider("Session Statistics")

    stats = compute_stats(segments)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            stat_card(str(stats["total_segments"]), "Total Segments"),
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            stat_card(str(stats["anomaly_count"]), "Anomalies"),
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            stat_card(str(stats["critical_flags"]), "Critical Flags"),
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            stat_card(f"{stats['avg_confidence']:.1%}", "Avg Confidence"),
            unsafe_allow_html=True,
        )

    # Extra stats row
    st.markdown("<br>", unsafe_allow_html=True)
    col5, col6 = st.columns(2)
    with col5:
        st.markdown(
            stat_card(str(stats["warning_flags"]), "Warning Flags"),
            unsafe_allow_html=True,
        )
    with col6:
        st.markdown(
            stat_card(str(stats["info_flags"]), "Info Flags"),
            unsafe_allow_html=True,
        )

    # Category distribution
    cat_dist = stats.get("category_distribution", {})
    if cat_dist:
        section_divider("Category Distribution")
        cat_html = '<div style="display:flex; flex-wrap:wrap; gap:12px;">'
        cat_colors = {
            "observation": "var(--blue)",
            "measurement": "var(--green)",
            "anomaly": "var(--amber)",
            "safety_alert": "var(--red)",
            "conclusion": "var(--purple)",
        }
        for cat, count in cat_dist.items():
            color = cat_colors.get(cat, "var(--accent)")
            cat_html += f"""
            <div class="aria-stat" style="flex:1; min-width:120px;">
                <div class="aria-stat-value" style="color:{color};">{count}</div>
                <div class="aria-stat-label">{cat.upper()}</div>
            </div>
            """
        cat_html += "</div>"
        st.markdown(cat_html, unsafe_allow_html=True)

    # Components mentioned
    components = stats.get("components_mentioned", [])
    if components:
        section_divider("Components Referenced")
        comp_html = '<div style="display:flex; flex-wrap:wrap; gap:6px;">'
        for comp in components:
            comp_html += (
                f'<span class="aria-badge aria-badge-blue" '
                f'style="font-size:0.72rem;">🔧 {comp}</span>'
            )
        comp_html += "</div>"
        st.markdown(comp_html, unsafe_allow_html=True)

    # ── Segment Table ───────────────────────────────────────────────
    section_divider("Segment Log")

    df = get_segments_dataframe(segments)
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)

    # ── Downloads ───────────────────────────────────────────────────
    section_divider("Export")

    col_dl1, col_dl2, col_dl3 = st.columns(3)

    with col_dl1:
        json_report = build_json_report(segments)
        st.download_button(
            label="📥 Download JSON",
            data=json_report,
            file_name=f"aria_report_{state.get_session_id()}.json",
            mime="application/json",
            use_container_width=True,
            key="btn_download_json",
        )

    with col_dl2:
        csv_report = build_csv_report(segments)
        st.download_button(
            label="📥 Download CSV",
            data=csv_report,
            file_name=f"aria_report_{state.get_session_id()}.csv",
            mime="text/csv",
            use_container_width=True,
            key="btn_download_csv",
        )

    with col_dl3:
        html_report = build_html_report(segments, state.get_session_id())
        st.download_button(
            label="📥 Download HTML",
            data=html_report,
            file_name=f"aria_report_{state.get_session_id()}.html",
            mime="text/html",
            use_container_width=True,
            key="btn_download_html",
        )
