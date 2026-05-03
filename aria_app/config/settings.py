"""
ARIA Application Settings
─────────────────────────
App-wide constants, thresholds, category labels, and configuration.
All values are tunable without touching business logic.
"""

# ── Whisper STT Configuration ───────────────────────────────────────────
WHISPER_MODEL: str = "base"
WHISPER_MODEL_OPTIONS: list[str] = ["tiny", "base", "small", "medium"]
WHISPER_LANGUAGE: str = "en"
WHISPER_FP16: bool = False  # CPU mode — keep False

# ── Confidence Thresholds ───────────────────────────────────────────────
CONFIDENCE_THRESHOLDS: dict[str, float] = {
    "green": 0.80,
    "yellow": 0.50,
}

# ── Flag Severity Levels ───────────────────────────────────────────────
FLAG_LEVELS: list[str] = ["INFO", "WARNING", "CRITICAL"]

# ── Segment Categories ─────────────────────────────────────────────────
CATEGORIES: list[str] = [
    "observation",
    "measurement",
    "anomaly",
    "safety_alert",
    "conclusion",
]

# ── Anomaly Detection ──────────────────────────────────────────────────
BASELINE_DEVIATION_THRESHOLD: float = 0.20  # ±20% from session baseline
MAX_QUERY_RESULTS: int = 10

# ── Text Cleaning ──────────────────────────────────────────────────────
FILLER_WORDS: list[str] = [
    "uh", "um", "er", "ah", "like", "you know",
    "I mean", "sort of", "kind of", "basically",
    "actually", "literally", "right", "okay so",
]

# ── Report Defaults ────────────────────────────────────────────────────
REPORT_TITLE: str = "ARIA Session Report"
REPORT_VERSION: str = "1.0.0"
APP_NAME: str = "ARIA — Advanced Research Intelligence Assistant"
APP_VERSION: str = "2.0.0"

# ── Summary Length ─────────────────────────────────────────────────────
SUMMARY_SENTENCE_COUNT: int = 2
