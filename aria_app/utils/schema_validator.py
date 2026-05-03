"""
ARIA Schema Validator
─────────────────────
Pydantic v2 models enforcing the ARIA output schema.
All structured output flows through these models.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class EntitiesModel(BaseModel):
    """Extracted entities from a transcript segment."""

    values: list[str] = Field(default_factory=list, description="Numeric values found")
    units: list[str] = Field(default_factory=list, description="Measurement units found")
    components: list[str] = Field(default_factory=list, description="Hardware components referenced")


class FlagModel(BaseModel):
    """A single anomaly or diagnostic flag."""

    level: str = Field(..., description="INFO | WARNING | CRITICAL")
    rule: str = Field(..., description="Rule identifier that triggered this flag")
    message: str = Field(..., description="Human-readable flag description")

    @field_validator("level")
    @classmethod
    def validate_level(cls, v: str) -> str:
        allowed = {"INFO", "WARNING", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"Flag level must be one of {allowed}, got '{v}'")
        return upper


class ARIASegment(BaseModel):
    """
    Primary output schema for a single ARIA analysis segment.
    Every transcript analysis produces one ARIASegment.
    """

    session_id: str = Field(..., description="Unique session identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    speaker_id: str = Field(default="unknown", description="Speaker identifier")
    raw_transcript: str = Field(..., description="Original STT text")
    corrected_transcript: str = Field(..., description="Cleaned and corrected text")
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Transcription quality score"
    )
    category: str = Field(
        default="observation",
        description="Segment classification",
    )
    entities: EntitiesModel = Field(
        default_factory=EntitiesModel,
        description="Extracted entities",
    )
    flags: list[FlagModel] = Field(
        default_factory=list,
        description="Anomaly and diagnostic flags",
    )
    summary: str = Field(default="", description="First 2 sentences of corrected transcript")

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        allowed = {
            "observation", "measurement", "anomaly",
            "safety_alert", "conclusion",
        }
        lower = v.lower()
        if lower not in allowed:
            raise ValueError(f"Category must be one of {allowed}, got '{v}'")
        return lower

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        from dateutil.parser import isoparse
        try:
            isoparse(v)
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid ISO 8601 timestamp: {v}") from exc
        return v


def validate(data_dict: dict) -> ARIASegment:
    """
    Validate a raw dictionary against the ARIA output schema.

    Parameters
    ----------
    data_dict : dict
        Raw analysis output.

    Returns
    -------
    ARIASegment
        Validated segment.

    Raises
    ------
    pydantic.ValidationError
        If the data does not conform to the schema.
    """
    return ARIASegment(**data_dict)
