from datetime import datetime, timezone

from shellscope.models.entry import EntryKind, TimelineEntry
from shellscope.timeline.builder import build_timeline


def test_build_timeline_sorts_chronologically() -> None:
    later = TimelineEntry(
        id="b",
        kind=EntryKind.note,
        timestamp=datetime(2024, 5, 1, 12, 10, tzinfo=timezone.utc),
        content="later",
    )
    earlier = TimelineEntry(
        id="a",
        kind=EntryKind.note,
        timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
        content="earlier",
    )

    assert [entry.content for entry in build_timeline([later, earlier])] == ["earlier", "later"]


def test_build_timeline_uses_id_for_stable_ties() -> None:
    timestamp = datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc)
    second = TimelineEntry(id="b", kind=EntryKind.note, timestamp=timestamp, content="second")
    first = TimelineEntry(id="a", kind=EntryKind.note, timestamp=timestamp, content="first")

    assert [entry.id for entry in build_timeline([second, first])] == ["a", "b"]

