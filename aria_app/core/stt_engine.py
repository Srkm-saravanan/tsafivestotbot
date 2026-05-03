"""
ARIA STT Engine
───────────────
Whisper-based audio transcription — fully offline.
Model is loaded once via @st.cache_resource.
"""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from typing import Any

import streamlit as st

from config.settings import WHISPER_FP16, WHISPER_LANGUAGE


@st.cache_resource(show_spinner=False)
def _load_whisper_model(model_size: str):
    """
    Load a Whisper model and cache it across reruns.
    Tries faster-whisper first, falls back to openai-whisper.
    """
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
        )
        return ("faster", model)
    except Exception:
        pass

    try:
        import whisper
        model = whisper.load_model(model_size)
        return ("openai", model)
    except Exception as exc:
        raise RuntimeError(
            f"Failed to load Whisper model '{model_size}'. "
            "Ensure 'openai-whisper' or 'faster-whisper' is installed."
        ) from exc


class WhisperEngine:
    """
    Unified wrapper around Whisper STT backends.
    Supports both openai-whisper and faster-whisper.
    """

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._backend: str | None = None
        self._model: Any = None

    def load_model(self, model_size: str | None = None) -> None:
        """Load (or reload) the Whisper model."""
        size = model_size or self.model_size
        self._backend, self._model = _load_whisper_model(size)
        self.model_size = size

    def transcribe_audio(self, audio_file) -> dict:
        """
        Transcribe an uploaded audio file.

        Parameters
        ----------
        audio_file : UploadedFile or file-like
            Audio data (.wav, .mp3, .m4a).

        Returns
        -------
        dict
            {
                "text": str,           # full transcript
                "segments": list,      # segment-level data
                "language": str,
                "duration": float,
            }
        """
        if self._model is None:
            self.load_model()

        # Write uploaded file to a temp file for Whisper
        suffix = ".wav"
        if hasattr(audio_file, "name"):
            suffix = Path(audio_file.name).suffix or ".wav"

        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            if hasattr(audio_file, "read"):
                tmp.write(audio_file.read())
                if hasattr(audio_file, "seek"):
                    audio_file.seek(0)
            else:
                tmp.write(audio_file)
            tmp_path = tmp.name

        try:
            if self._backend == "faster":
                return self._transcribe_faster(tmp_path)
            else:
                return self._transcribe_openai(tmp_path)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def _transcribe_faster(self, audio_path: str) -> dict:
        """Transcribe using faster-whisper backend."""
        segments_gen, info = self._model.transcribe(
            audio_path,
            language=WHISPER_LANGUAGE,
            beam_size=5,
            word_timestamps=True,
        )
        segments_list = []
        full_text_parts = []

        for seg in segments_gen:
            seg_data = {
                "id": seg.id,
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip(),
                "avg_logprob": seg.avg_logprob,
                "no_speech_prob": seg.no_speech_prob,
                "words": [],
            }
            if seg.words:
                for w in seg.words:
                    seg_data["words"].append({
                        "word": w.word,
                        "start": w.start,
                        "end": w.end,
                        "probability": w.probability,
                    })
            segments_list.append(seg_data)
            full_text_parts.append(seg.text.strip())

        return {
            "text": " ".join(full_text_parts),
            "segments": segments_list,
            "language": info.language if hasattr(info, "language") else WHISPER_LANGUAGE,
            "duration": info.duration if hasattr(info, "duration") else 0.0,
        }

    def _transcribe_openai(self, audio_path: str) -> dict:
        """Transcribe using openai-whisper backend."""
        result = self._model.transcribe(
            audio_path,
            language=WHISPER_LANGUAGE,
            fp16=WHISPER_FP16,
            word_timestamps=True,
        )
        segments_list = []
        for seg in result.get("segments", []):
            seg_data = {
                "id": seg.get("id", 0),
                "start": seg.get("start", 0.0),
                "end": seg.get("end", 0.0),
                "text": seg.get("text", "").strip(),
                "avg_logprob": seg.get("avg_logprob", 0.0),
                "no_speech_prob": seg.get("no_speech_prob", 0.0),
                "words": [],
            }
            for w in seg.get("words", []):
                seg_data["words"].append({
                    "word": w.get("word", ""),
                    "start": w.get("start", 0.0),
                    "end": w.get("end", 0.0),
                    "probability": w.get("probability", 0.0),
                })
            segments_list.append(seg_data)

        return {
            "text": result.get("text", "").strip(),
            "segments": segments_list,
            "language": result.get("language", WHISPER_LANGUAGE),
            "duration": segments_list[-1]["end"] if segments_list else 0.0,
        }


def get_audio_info(audio_file) -> dict:
    """
    Get audio file metadata using librosa.

    Returns
    -------
    dict
        {"duration": float, "sample_rate": int, "channels": int}
    """
    import tempfile
    from pathlib import Path

    suffix = ".wav"
    if hasattr(audio_file, "name"):
        suffix = Path(audio_file.name).suffix or ".wav"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        if hasattr(audio_file, "read"):
            tmp.write(audio_file.read())
            if hasattr(audio_file, "seek"):
                audio_file.seek(0)
        else:
            tmp.write(audio_file)
        tmp_path = tmp.name

    try:
        import librosa
        y, sr = librosa.load(tmp_path, sr=None, mono=False)
        duration = librosa.get_duration(y=y, sr=sr)
        channels = 1 if y.ndim == 1 else y.shape[0]
        return {
            "duration": round(duration, 2),
            "sample_rate": sr,
            "channels": channels,
        }
    except Exception:
        return {"duration": 0.0, "sample_rate": 0, "channels": 0}
    finally:
        Path(tmp_path).unlink(missing_ok=True)
