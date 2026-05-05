from datetime import datetime, timezone

from shellscope.models.entry import EntryKind, TimelineEntry


def test_timeline_entry_normalizes_tags() -> None:
    entry = TimelineEntry(
        kind=EntryKind.note,
        timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
        content="note",
        tags=[" evidence ", "Evidence", "", "scope"],
    )

    assert entry.tags == ["evidence", "scope"]
