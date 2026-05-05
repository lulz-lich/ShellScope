from __future__ import annotations

from collections.abc import Iterable

from shellscope.models.entry import TimelineEntry


def build_timeline(entries: Iterable[TimelineEntry]) -> list[TimelineEntry]:
    """Return entries in stable chronological order."""
    return sorted(entries, key=lambda entry: (entry.timestamp, entry.id))

