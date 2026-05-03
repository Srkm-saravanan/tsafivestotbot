"""
ARIA UI Components
──────────────────
Reusable UI elements: badges, cards, JSON viewer, section dividers.
"""

from __future__ import annotations

import json

import streamlit as st

from config.settings import CONFIDENCE_THRESHOLDS


def confidence_badge(score: float) -> str:
    """Render a confidence score as a colored pill badge (HTML)."""
    if score >= CONFIDENCE_THRESHOLDS["green"]:
        css_class = "aria-badge-green"
        icon = "●"
    elif score >= CONFIDENCE_THRESHOLDS["yellow"]:
        css_class = "aria-badge-yellow"
        icon = "●"
    else:
        css_class = "aria-badge-red"
        icon = "●"
    return f'<span class="aria-badge {css_class}">{icon} {score:.1%}</span>'


def flag_badge(level: str, message: str) -> str:
    """Render a flag as a styled badge (HTML)."""
    level_upper = level.upper()
    css_map = {
        "INFO": "aria-flag-info",
        "WARNING": "aria-flag-warning",
        "CRITICAL": "aria-flag-critical",
    }
    icon_map = {
        "INFO": "ℹ️",
        "WARNING": "⚠️",
        "CRITICAL": "🚨",
    }
    css_class = css_map.get(level_upper, "aria-flag-info")
    icon = icon_map.get(level_upper, "ℹ️")
    return f'<span class="aria-flag {css_class}">{icon} {level_upper}: {message}</span>'


def category_tag(category: str) -> str:
    """Render a category as a styled tag (HTML)."""
    cat_lower = category.lower()
    return f'<span class="aria-category aria-cat-{cat_lower}">{category.upper()}</span>'


def stat_card(value: str, label: str) -> str:
    """Render a stat card (HTML)."""
    return f"""
    <div class="aria-stat">
        <div class="aria-stat-value">{value}</div>
        <div class="aria-stat-label">{label}</div>
    </div>
    """


def section_divider(title: str):
    """Render a styled section divider."""
    st.markdown(
        f'<div class="aria-section-divider"><span class="aria-section-title">{title}</span></div>',
        unsafe_allow_html=True,
    )


def transcript_panel(text: str):
    """Render transcript text in a styled monospace panel."""
    st.markdown(
        f'<div class="aria-transcript">{text}</div>',
        unsafe_allow_html=True,
    )


def json_viewer(data: dict):
    """Render a JSON object in a styled viewer."""
    st.json(data)


def empty_state(icon: str, message: str):
    """Render an empty state placeholder."""
    st.markdown(
        f"""
        <div class="aria-empty-state">
            <div class="aria-empty-icon">{icon}</div>
            <div class="aria-empty-text">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_segment_card(segment: dict):
    """Render a full segment analysis card."""
    conf = segment.get("confidence_score", 0.0)
    category = segment.get("category", "observation")
    flags = segment.get("flags", [])
    entities = segment.get("entities", {})
    corrected = segment.get("corrected_transcript", "")
    summary = segment.get("summary", "")
    timestamp = segment.get("timestamp", "")[:19]
    speaker = segment.get("speaker_id", "unknown")

    # Header row
    header_html = f"""
    <div class="aria-card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
            <div style="display:flex; align-items:center; gap:8px;">
                {category_tag(category)}
                {confidence_badge(conf)}
            </div>
            <div style="font-family:var(--font-mono); font-size:0.75rem; color:var(--text-muted);">
                🕐 {timestamp} &nbsp;|&nbsp; 👤 {speaker}
            </div>
        </div>
    """

    # Summary
    if summary:
        header_html += f'<div style="font-size:0.9rem; color:var(--text-primary); margin-bottom:12px; line-height:1.6;">{summary}</div>'

    # Flags
    if flags:
        header_html += '<div style="margin-bottom:12px;">'
        for f in flags:
            header_html += flag_badge(f.get("level", "INFO"), f.get("message", ""))
        header_html += "</div>"

    # Entities
    entity_parts = []
    if entities.get("values"):
        vals = ", ".join(entities["values"][:5])
        entity_parts.append(f'<span style="color:var(--green);">📊 Values: {vals}</span>')
    if entities.get("units"):
        units = ", ".join(entities["units"][:5])
        entity_parts.append(f'<span style="color:var(--blue);">📐 Units: {units}</span>')
    if entities.get("components"):
        comps = ", ".join(entities["components"][:5])
        entity_parts.append(f'<span style="color:var(--purple);">🔧 Components: {comps}</span>')

    if entity_parts:
        header_html += '<div style="display:flex; flex-wrap:wrap; gap:16px; font-size:0.8rem; font-family:var(--font-mono);">'
        header_html += "".join(entity_parts)
        header_html += "</div>"

    header_html += "</div>"
    st.markdown(header_html, unsafe_allow_html=True)

    # Corrected transcript in expander
    with st.expander("📝 Full Corrected Transcript"):
        transcript_panel(corrected)

    # JSON output in expander
    with st.expander("🔍 Raw JSON Output"):
        json_viewer(segment)
