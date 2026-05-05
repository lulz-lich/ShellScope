from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from shellscope.models.entry import EntryKind, Severity, TimelineEntry


class Engagement(BaseModel):
    name: str = "Untitled Engagement"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    entries: list[TimelineEntry] = Field(default_factory=list)

    def add_entry(
        self,
        *,
        kind: EntryKind,
        timestamp: datetime,
        content: str,
        command: str | None = None,
        target: str | None = None,
        phase: str | None = None,
        severity: Severity = Severity.info,
        tags: list[str] | None = None,
        source: str | None = None,
    ) -> TimelineEntry:
        entry = TimelineEntry(
            kind=kind,
            timestamp=timestamp,
            content=content,
            command=command,
            target=target,
            phase=phase,
            severity=severity,
            tags=tags or [],
            source=source,
        )
        self.entries.append(entry)
        return entry

