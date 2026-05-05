from datetime import datetime, timezone

from shellscope.models.entry import EntryKind, Severity, TimelineEntry
from shellscope.timeline.filters import filter_entries


def _entry(
    content: str,
    *,
    target: str = "app01",
    phase: str = "discovery",
    severity: Severity = Severity.info,
    kind: EntryKind = EntryKind.note,
    tags: list[str] | None = None,
) -> TimelineEntry:
    return TimelineEntry(
        kind=kind,
        timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
        content=content,
        command=content if kind == EntryKind.command else None,
        target=target,
        phase=phase,
        severity=severity,
        tags=tags or [],
    )


def test_filter_entries_by_metadata() -> None:
    entries = [
        _entry("health check", phase="validation", severity=Severity.low, tags=["evidence"]),
        _entry("planning note", target="app02", phase="planning"),
    ]

    filtered = filter_entries(entries, target="app01", phase="validation", severity=Severity.low, tag="evidence")

    assert [entry.content for entry in filtered] == ["health check"]


def test_filter_entries_searches_content_and_command() -> None:
    entries = [
        _entry("curl -I https://example.internal/health", kind=EntryKind.command),
        _entry("scope confirmed"),
    ]

    filtered = filter_entries(entries, search="HEALTH")

    assert [entry.kind for entry in filtered] == [EntryKind.command]

