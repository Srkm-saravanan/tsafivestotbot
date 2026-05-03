"""
ARIA Session State Manager
───────────────────────────
Central management of all st.session_state keys.
Every module accesses session state exclusively through this module.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import streamlit as st


# ── Key Registry ────────────────────────────────────────────────────────

_DEFAULTS: dict = {
    "session_id": None,          # str — current session identifier
    "speaker_id": "operator-1",  # str — default speaker
    "phase": "initialization",   # str — experiment phase
    "segments": [],              # list[dict] — analyzed ARIASegments as dicts
    "query_history": [],         # list[dict] — past queries and results
    "audio_log": [],             # list[dict] — audio file processing log
    "whisper_model_size": "base",
    "initialized": False,
}


def init_session_state() -> None:
    """
    Initialize all session state keys with defaults.
    Safe to call multiple times — only sets values that don't already exist.
    """
    for key, default in _DEFAULTS.items():
        if key not in st.session_state:
            if isinstance(default, list):
                st.session_state[key] = list(default)  # fresh copy
            else:
                st.session_state[key] = default

    # Generate session ID on first init
    if st.session_state["session_id"] is None:
        st.session_state["session_id"] = _generate_session_id()

    st.session_state["initialized"] = True


def _generate_session_id() -> str:
    """Generate a unique session ID."""
    ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    short_uuid = uuid.uuid4().hex[:6].upper()
    return f"ARIA-{ts}-{short_uuid}"


# ── Getters ─────────────────────────────────────────────────────────────

def get(key: str):
    """Get a session state value by key."""
    return st.session_state.get(key, _DEFAULTS.get(key))


def get_segments() -> list[dict]:
    """Get all analyzed segments."""
    return st.session_state.get("segments", [])


def get_session_id() -> str:
    """Get current session ID."""
    return st.session_state.get("session_id", "UNKNOWN")


def get_speaker_id() -> str:
    """Get current speaker ID."""
    return st.session_state.get("speaker_id", "unknown")


def get_phase() -> str:
    """Get current experiment phase."""
    return st.session_state.get("phase", "initialization")


def get_query_history() -> list[dict]:
    """Get query history."""
    return st.session_state.get("query_history", [])


def get_audio_log() -> list[dict]:
    """Get audio processing log."""
    return st.session_state.get("audio_log", [])


# ── Setters ─────────────────────────────────────────────────────────────

def set_value(key: str, value) -> None:
    """Set a session state value."""
    st.session_state[key] = value


def add_segment(segment_dict: dict) -> None:
    """Append an analyzed segment to the session."""
    segments = get_segments()
    segments.append(segment_dict)
    st.session_state["segments"] = segments


def add_query(query_record: dict) -> None:
    """Append a query result to history."""
    history = get_query_history()
    history.append(query_record)
    st.session_state["query_history"] = history


def add_audio_log_entry(entry: dict) -> None:
    """Append an audio processing log entry."""
    log = get_audio_log()
    log.append(entry)
    st.session_state["audio_log"] = log


def clear_segments() -> None:
    """Clear all segments (new session)."""
    st.session_state["segments"] = []


def reset_session() -> None:
    """Reset the entire session to defaults."""
    for key, default in _DEFAULTS.items():
        if isinstance(default, list):
            st.session_state[key] = list(default)
        else:
            st.session_state[key] = default
    st.session_state["session_id"] = _generate_session_id()
    st.session_state["initialized"] = True


# ── Statistics ──────────────────────────────────────────────────────────

def get_segment_count() -> int:
    """Total number of analyzed segments."""
    return len(get_segments())


def get_last_flag() -> str | None:
    """Get the most recent flag message, or None."""
    segments = get_segments()
    if not segments:
        return None
    for seg in reversed(segments):
        flags = seg.get("flags", [])
        if flags:
            last = flags[-1]
            return f"[{last.get('level', '?')}] {last.get('message', 'N/A')}"
    return None


def get_critical_count() -> int:
    """Count of CRITICAL flags across all segments."""
    count = 0
    for seg in get_segments():
        for flag in seg.get("flags", []):
            if flag.get("level") == "CRITICAL":
                count += 1
    return count


def get_avg_confidence() -> float:
    """Average confidence score across all segments."""
    segments = get_segments()
    if not segments:
        return 0.0
    scores = [s.get("confidence_score", 0.0) for s in segments]
    return sum(scores) / len(scores)
