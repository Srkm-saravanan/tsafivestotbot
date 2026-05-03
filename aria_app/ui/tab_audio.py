"""
ARIA [AUDIO] Tab
────────────────
Upload audio, run Whisper transcription, then analyze.
"""

from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from core.stt_engine import WhisperEngine, get_audio_info
from core.transcript_analyzer import analyze
from ui.components import empty_state, render_segment_card, section_divider
from utils import session_state as state


def render():
    """Render the AUDIO tab."""
    section_divider("Audio Upload & Transcription")

    # File upload
    uploaded_file = st.file_uploader(
        "Upload audio file",
        type=["wav", "mp3", "m4a", "ogg", "flac"],
        key="audio_upload",
    )

    if uploaded_file is not None:
        # Show audio info
        st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")

        try:
            info = get_audio_info(uploaded_file)
            info_html = f"""
            <div class="aria-audio-info">
                <div class="aria-audio-stat">
                    <div class="aria-audio-stat-value">{info['duration']:.1f}s</div>
                    <div class="aria-audio-stat-label">Duration</div>
                </div>
                <div class="aria-audio-stat">
                    <div class="aria-audio-stat-value">{info['sample_rate']:,} Hz</div>
                    <div class="aria-audio-stat-label">Sample Rate</div>
                </div>
                <div class="aria-audio-stat">
                    <div class="aria-audio-stat-value">{info['channels']}</div>
                    <div class="aria-audio-stat-label">Channels</div>
                </div>
                <div class="aria-audio-stat">
                    <div class="aria-audio-stat-value">{uploaded_file.name.split('.')[-1].upper()}</div>
                    <div class="aria-audio-stat-label">Format</div>
                </div>
            </div>
            """
            st.markdown(info_html, unsafe_allow_html=True)
        except Exception:
            pass

        # Whisper model selection
        model_size = state.get("whisper_model_size")
        st.markdown(
            f'<div style="font-size:0.8rem; color:var(--text-muted); margin-bottom:8px;">'
            f'Using Whisper model: <span style="color:var(--accent); font-weight:600;">{model_size}</span> '
            f'(change in sidebar)</div>',
            unsafe_allow_html=True,
        )

        # Transcribe button
        if st.button("🎙️ Transcribe & Analyze", use_container_width=True, key="btn_transcribe_audio"):
            with st.spinner("ARIA is transcribing audio… This may take a moment."):
                try:
                    engine = WhisperEngine(model_size=model_size)
                    engine.load_model()
                    result = engine.transcribe_audio(uploaded_file)
                except Exception as e:
                    st.error(f"❌ Transcription failed: {e}")
                    st.info(
                        "💡 Make sure `openai-whisper` or `faster-whisper` is installed. "
                        "Run: `pip install openai-whisper` or `pip install faster-whisper`"
                    )
                    return

            raw_text = result.get("text", "")
            whisper_segments = result.get("segments", [])

            if not raw_text.strip():
                st.warning("⚠️ No speech detected in the audio file.")
                return

            # Show raw transcript
            section_divider("Raw Transcript")
            st.markdown(
                f'<div class="aria-transcript">{raw_text}</div>',
                unsafe_allow_html=True,
            )

            # Analyze
            with st.spinner("ARIA is analyzing transcript…"):
                analysis_result = analyze(
                    raw_text=raw_text,
                    session_id=state.get_session_id(),
                    speaker_id=state.get_speaker_id(),
                    session_segments=state.get_segments(),
                    whisper_segments=whisper_segments,
                )

            # Store
            state.add_segment(analysis_result)
            state.add_audio_log_entry({
                "filename": uploaded_file.name,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "duration": result.get("duration", 0),
                "model": model_size,
                "text_length": len(raw_text),
            })

            # Display
            section_divider("Analysis Result")
            render_segment_card(analysis_result)
            st.success("✅ Audio transcribed, analyzed, and added to session.")

    else:
        empty_state(
            "🎙️",
            "Upload a .wav, .mp3, or .m4a audio file to transcribe and analyze."
        )
