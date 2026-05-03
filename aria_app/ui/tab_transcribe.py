"""
ARIA [TRANSCRIBE] Tab
─────────────────────
Text input + full analysis output.
"""

from __future__ import annotations

import streamlit as st

from core.transcript_analyzer import analyze
from ui.components import empty_state, render_segment_card, section_divider
from utils import session_state as state


def render():
    """Render the TRANSCRIBE tab."""
    section_divider("Manual Transcript Input")

    # Input area
    raw_text = st.text_area(
        "Paste raw STT transcript",
        height=180,
        placeholder=(
            "Example: Uh reading shows 0.75 Newtons on the inertial dampener, "
            "um that's within expected range. GWM array frequency stable at 9.8 GHz..."
        ),
        key="transcribe_input",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        session_id = st.text_input(
            "Session ID (override)",
            value=state.get_session_id(),
            key="transcribe_session_id",
        )
    with col2:
        speaker_id = st.text_input(
            "Speaker ID",
            value=state.get_speaker_id(),
            key="transcribe_speaker_id",
        )
    with col3:
        phase = st.text_input(
            "Phase",
            value=state.get_phase(),
            key="transcribe_phase",
            disabled=True,
        )

    # Analyze button
    if st.button("🔬 Analyze Transcript", use_container_width=True, key="btn_analyze_text"):
        if not raw_text or not raw_text.strip():
            st.warning("⚠️ Please enter transcript text before analyzing.")
            return

        with st.spinner("ARIA is analyzing…"):
            result = analyze(
                raw_text=raw_text.strip(),
                session_id=session_id,
                speaker_id=speaker_id,
                session_segments=state.get_segments(),
            )

        # Store segment
        state.add_segment(result)

        # Display result
        section_divider("Analysis Result")
        render_segment_card(result)

        st.success("✅ Segment analyzed and added to session.")

    # Show previous segments if any
    segments = state.get_segments()
    if segments:
        section_divider(f"Session History ({len(segments)} segments)")
        for i, seg in enumerate(reversed(segments), 1):
            with st.expander(
                f"Segment {len(segments) - i + 1} — "
                f"{seg.get('category', 'N/A').upper()} — "
                f"{seg.get('timestamp', '')[:19]}"
            ):
                render_segment_card(seg)
    elif not raw_text:
        empty_state(
            "📝",
            "Paste a raw STT transcript above and click Analyze to begin."
        )
