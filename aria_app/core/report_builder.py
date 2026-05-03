"""
ARIA Report Builder
───────────────────
Aggregates analyzed segments and exports to JSON + CSV formats.
Computes session-level statistics.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

import pandas as pd
from jinja2 import Environment, FileSystemLoader

from config.settings import APP_NAME, APP_VERSION, REPORT_TITLE, REPORT_VERSION


def build_json_report(segments: list[dict]) -> str:
    """
    Build a complete JSON report from all session segments.

    Parameters
    ----------
    segments : list[dict]
        All ARIASegment dictionaries.

    Returns
    -------
    str
        Pretty-printed JSON string.
    """
    stats = compute_stats(segments)

    report = {
        "report": {
            "title": REPORT_TITLE,
            "version": REPORT_VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "generator": f"{APP_NAME} v{APP_VERSION}",
        },
        "statistics": stats,
        "segments": segments,
    }

    return json.dumps(report, indent=2, default=str, ensure_ascii=False)


def build_html_report(segments: list[dict], session_id: str) -> str:
    """
    Build a complete HTML report using Jinja2.

    Parameters
    ----------
    segments : list[dict]
        All ARIASegment dictionaries.
    session_id : str
        The current session identifier.

    Returns
    -------
    str
        Rendered HTML string.
    """
    stats = compute_stats(segments)
    
    # Setup Jinja2 environment
    template_dir = os.path.dirname(os.path.abspath(__file__))
    env = Environment(loader=FileSystemLoader(template_dir))
    
    try:
        template = env.get_template("report_template.html")
    except Exception as e:
        return f"Error loading template: {str(e)}"

    html_content = template.render(
        title=REPORT_TITLE,
        session_id=session_id,
        generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        stats=stats,
        segments=segments,
        app_name=APP_NAME,
        app_version=APP_VERSION
    )
    
    return html_content


def build_csv_report(segments: list[dict]) -> str:
    """
    Build a CSV report from all session segments.

    Parameters
    ----------
    segments : list[dict]
        All ARIASegment dictionaries.

    Returns
    -------
    str
        CSV formatted string.
    """
    if not segments:
        return ""

    rows = []
    for seg in segments:
        entities = seg.get("entities", {})
        flags = seg.get("flags", [])

        row = {
            "session_id": seg.get("session_id", ""),
            "timestamp": seg.get("timestamp", ""),
            "speaker_id": seg.get("speaker_id", ""),
            "category": seg.get("category", ""),
            "confidence_score": seg.get("confidence_score", 0.0),
            "raw_transcript": seg.get("raw_transcript", ""),
            "corrected_transcript": seg.get("corrected_transcript", ""),
            "summary": seg.get("summary", ""),
            "values": "; ".join(entities.get("values", [])),
            "units": "; ".join(entities.get("units", [])),
            "components": "; ".join(entities.get("components", [])),
            "flag_count": len(flags),
            "critical_flags": sum(1 for f in flags if f.get("level") == "CRITICAL"),
            "warning_flags": sum(1 for f in flags if f.get("level") == "WARNING"),
            "info_flags": sum(1 for f in flags if f.get("level") == "INFO"),
            "flag_details": " | ".join(
                f"[{f.get('level')}] {f.get('message', '')}" for f in flags
            ),
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    return df.to_csv(index=False)


def compute_stats(segments: list[dict]) -> dict:
    """
    Compute session-level statistics.

    Parameters
    ----------
    segments : list[dict]
        All ARIASegment dictionaries.

    Returns
    -------
    dict
        {
            "total_segments": int,
            "anomaly_count": int,
            "critical_flags": int,
            "warning_flags": int,
            "info_flags": int,
            "avg_confidence": float,
            "category_distribution": dict,
            "components_mentioned": list,
        }
    """
    if not segments:
        return {
            "total_segments": 0,
            "anomaly_count": 0,
            "critical_flags": 0,
            "warning_flags": 0,
            "info_flags": 0,
            "avg_confidence": 0.0,
            "category_distribution": {},
            "components_mentioned": [],
        }

    total = len(segments)
    anomaly_count = sum(1 for s in segments if s.get("category") == "anomaly")
    critical = 0
    warning = 0
    info = 0
    confidence_sum = 0.0
    category_dist: dict[str, int] = {}
    all_components: set[str] = set()

    for seg in segments:
        # Confidence
        confidence_sum += seg.get("confidence_score", 0.0)

        # Category distribution
        cat = seg.get("category", "observation")
        category_dist[cat] = category_dist.get(cat, 0) + 1

        # Flags
        for flag in seg.get("flags", []):
            level = flag.get("level", "")
            if level == "CRITICAL":
                critical += 1
            elif level == "WARNING":
                warning += 1
            elif level == "INFO":
                info += 1

        # Components
        entities = seg.get("entities", {})
        for comp in entities.get("components", []):
            all_components.add(comp)

    return {
        "total_segments": total,
        "anomaly_count": anomaly_count,
        "critical_flags": critical,
        "warning_flags": warning,
        "info_flags": info,
        "avg_confidence": round(confidence_sum / total, 3) if total else 0.0,
        "category_distribution": category_dist,
        "components_mentioned": sorted(all_components),
    }


def get_segments_dataframe(segments: list[dict]) -> pd.DataFrame:
    """
    Convert segments to a pandas DataFrame for display.

    Parameters
    ----------
    segments : list[dict]
        All ARIASegment dictionaries.

    Returns
    -------
    pd.DataFrame
    """
    if not segments:
        return pd.DataFrame()

    rows = []
    for i, seg in enumerate(segments, 1):
        flags = seg.get("flags", [])
        rows.append({
            "#": i,
            "Timestamp": seg.get("timestamp", "")[:19],
            "Speaker": seg.get("speaker_id", ""),
            "Category": seg.get("category", "").upper(),
            "Confidence": f"{seg.get('confidence_score', 0.0):.1%}",
            "Flags": len(flags),
            "Summary": seg.get("summary", "")[:80],
        })

    return pd.DataFrame(rows)
