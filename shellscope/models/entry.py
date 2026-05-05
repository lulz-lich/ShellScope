from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class EntryKind(str, Enum):
    command = "command"
    note = "note"
    command_output = "command_output"
    screenshot = "screenshot"


class Severity(str, Enum):
    info = "info"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TimelineEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    kind: EntryKind
    timestamp: datetime
    content: str
    command: str | None = None
    target: str | None = None
    phase: str | None = None
    severity: Severity = Severity.info
    tags: list[str] = Field(default_factory=list)
    source: str | None = None

    @field_validator("timestamp")
    @classmethod
    def normalize_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        seen: set[str] = set()
        normalized: list[str] = []
        for tag in value:
            clean = tag.strip()
            folded = clean.casefold()
            if clean and folded not in seen:
                seen.add(folded)
                normalized.append(clean)
        return normalized
