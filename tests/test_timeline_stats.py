from datetime import datetime, timezone

from shellscope.models.entry import EntryKind, Severity, TimelineEntry
from shellscope.timeline.stats import calculate_stats


def test_calculate_stats_counts_core_dimensions() -> None:
    entries = [
        TimelineEntry(
            kind=EntryKind.note,
            timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
            content="start",
            target="app01",
            phase="planning",
            severity=Severity.info,
        ),
        TimelineEntry(
            kind=EntryKind.command,
            timestamp=datetime(2024, 5, 1, 12, 5, tzinfo=timezone.utc),
            content="curl health",
            command="curl health",
            target="app01",
            phase="validation",
            severity=Severity.low,
        ),
    ]

    stats = calculate_stats(entries)

    assert stats.total == 2
    assert stats.first_seen == "2024-05-01T12:00:00+00:00"
    assert stats.last_seen == "2024-05-01T12:05:00+00:00"
    assert stats.by_target["app01"] == 2
    assert stats.by_phase["validation"] == 1
    assert stats.by_severity["low"] == 1
