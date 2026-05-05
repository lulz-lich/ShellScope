from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from shellscope.models.entry import TimelineEntry
from shellscope.timeline.builder import build_timeline


@dataclass(frozen=True)
class TimelineStats:
    total: int
    first_seen: str | None
    last_seen: str | None
    by_kind: Counter[str]
    by_phase: Counter[str]
    by_target: Counter[str]
    by_severity: Counter[str]


def calculate_stats(entries: list[TimelineEntry]) -> TimelineStats:
    ordered = build_timeline(entries)
    return TimelineStats(
        total=len(ordered),
        first_seen=ordered[0].timestamp.isoformat() if ordered else None,
        last_seen=ordered[-1].timestamp.isoformat() if ordered else None,
        by_kind=Counter(entry.kind.value for entry in ordered),
        by_phase=Counter(entry.phase or "unassigned" for entry in ordered),
        by_target=Counter(entry.target or "unassigned" for entry in ordered),
        by_severity=Counter(entry.severity.value for entry in ordered),
    )

