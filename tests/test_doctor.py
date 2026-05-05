from datetime import datetime, timezone

from shellscope.models.engagement import Engagement
from shellscope.models.entry import EntryKind, TimelineEntry
from shellscope.storage.doctor import inspect_engagement


def test_doctor_warns_on_empty_engagement() -> None:
    result = inspect_engagement(Engagement(name="Empty"))

    assert result.ok
    assert "engagement has no timeline entries yet" in result.warnings


def test_doctor_errors_on_duplicate_ids() -> None:
    timestamp = datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc)
    engagement = Engagement(
        name="Duplicate",
        entries=[
            TimelineEntry(id="same", kind=EntryKind.note, timestamp=timestamp, content="a"),
            TimelineEntry(id="same", kind=EntryKind.note, timestamp=timestamp, content="b"),
        ],
    )

    result = inspect_engagement(engagement)

    assert not result.ok
    assert result.errors == ["duplicate entry ids: same"]
