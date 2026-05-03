"""
ARIA — Advanced Research Intelligence Assistant
════════════════════════════════════════════════
Entry point: routing + layout shell only.
Zero business logic lives here.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure the app directory is on the path for local imports
_APP_DIR = Path(__file__).resolve().parent
if str(_APP_DIR) not in sys.path:
    sys.path.insert(0, str(_APP_DIR))

import streamlit as st

# ── Page Config (must be first Streamlit call) ──────────────────────
st.set_page_config(
    page_title="ARIA — STT Analysis Pipeline",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "## ARIA v2.0.0\n"
            "Advanced Research Intelligence Assistant\n\n"
            "Fully offline STT analysis pipeline for aerospace research.\n"
            "No API keys required."
        ),
    },
)

# ── Initialize Session State ───────────────────────────────────────
from utils.session_state import init_session_state
init_session_state()

# ── Inject Theme CSS ───────────────────────────────────────────────
from ui.theme import inject_theme
inject_theme()

# ── Render Sidebar ─────────────────────────────────────────────────
from ui.sidebar import render_sidebar
render_sidebar()

# ── Main Header ────────────────────────────────────────────────────
st.markdown(
    """
    <div class="aria-header">
        <div class="aria-logo-text">ARIA</div>
        <div class="aria-subtitle">STT Analysis Pipeline • Fully Offline</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Tab Layout ─────────────────────────────────────────────────────
from ui.tab_transcribe import render as render_transcribe
from ui.tab_audio import render as render_audio
from ui.tab_query import render as render_query
from ui.tab_reports import render as render_reports

tab_transcribe, tab_audio, tab_query, tab_reports = st.tabs([
    "📝 TRANSCRIBE",
    "🎙️ AUDIO",
    "🔍 QUERY",
    "📊 REPORTS",
])

with tab_transcribe:
    render_transcribe()

with tab_audio:
    render_audio()

with tab_query:
    render_query()

with tab_reports:
    render_reports()
