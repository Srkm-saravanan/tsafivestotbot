"""
ARIA Sidebar — Session config panel.
Always visible, shows live session stats.
"""

from __future__ import annotations

import streamlit as st

from config.settings import WHISPER_MODEL_OPTIONS
from utils import session_state as state


def render_sidebar():
    """Render the sidebar with session config and live stats."""
    with st.sidebar:
        # Logo
        st.markdown(
            """
            <div class="aria-header">
                <div class="aria-logo-text">ARIA</div>
                <div class="aria-subtitle">Advanced Research Intelligence Assistant</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        # ── Session Configuration ───────────────────────────────────
        st.markdown("### ⚙️ Session Config")

        session_id = st.text_input(
            "Session ID",
            value=state.get_session_id(),
            key="sidebar_session_id",
        )
        if session_id != state.get_session_id():
            state.set_value("session_id", session_id)

        speaker_id = st.text_input(
            "Speaker ID",
            value=state.get_speaker_id(),
            key="sidebar_speaker_id",
        )
        if speaker_id != state.get_speaker_id():
            state.set_value("speaker_id", speaker_id)

        phase = st.selectbox(
            "Experiment Phase",
            options=[
                "initialization",
                "calibration",
                "testing",
                "measurement",
                "analysis",
                "shutdown",
            ],
            index=0,
            key="sidebar_phase",
        )
        state.set_value("phase", phase)

        whisper_size = st.selectbox(
            "Whisper Model",
            options=WHISPER_MODEL_OPTIONS,
            index=WHISPER_MODEL_OPTIONS.index(state.get("whisper_model_size")),
            key="sidebar_whisper_model",
        )
        state.set_value("whisper_model_size", whisper_size)

        st.markdown("---")

        # ── Live Stats ──────────────────────────────────────────────
        st.markdown("### 📊 Live Stats")

        seg_count = state.get_segment_count()
        critical_count = state.get_critical_count()
        avg_conf = state.get_avg_confidence()
        last_flag = state.get_last_flag()

        stats_html = f"""
        <div class="sidebar-stat-row">
            <span class="sidebar-stat-label">Segments</span>
            <span class="sidebar-stat-value">{seg_count}</span>
        </div>
        <div class="sidebar-stat-row">
            <span class="sidebar-stat-label">Critical Flags</span>
            <span class="sidebar-stat-value" style="color: {'var(--red)' if critical_count > 0 else 'var(--accent)'};">{critical_count}</span>
        </div>
        <div class="sidebar-stat-row">
            <span class="sidebar-stat-label">Avg Confidence</span>
            <span class="sidebar-stat-value">{avg_conf:.1%}</span>
        </div>
        """
        st.markdown(stats_html, unsafe_allow_html=True)

        if last_flag:
            st.markdown(
                f'<div style="margin-top:12px; font-size:0.75rem; color:var(--text-muted);">Last Flag:</div>'
                f'<div style="font-family:var(--font-mono); font-size:0.78rem; color:var(--amber); margin-top:4px;">{last_flag}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # ── Session Controls ────────────────────────────────────────
        st.markdown("### 🔄 Controls")

        if st.button("🗑️ Clear Session", use_container_width=True, key="btn_clear"):
            state.reset_session()
            st.rerun()

        st.markdown(
            '<div style="text-align:center; margin-top:24px; font-size:0.65rem; color:var(--text-muted);">'
            'ARIA v2.0.0 • Fully Offline • No API Keys'
            '</div>',
            unsafe_allow_html=True,
        )
