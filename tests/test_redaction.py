from datetime import datetime, timezone

from shellscope.models.engagement import Engagement
from shellscope.models.entry import EntryKind, TimelineEntry
from shellscope.reports.redaction import redact_engagement, redact_text


def test_redact_text_masks_common_secret_patterns() -> None:
    text = "Authorization: Bearer abc123 token=supersecret password=hunter2"

    assert redact_text(text) == "Authorization: Bearer [REDACTED] token=[REDACTED] password=[REDACTED]"


def test_redact_engagement_does_not_mutate_original() -> None:
    engagement = Engagement(
        entries=[
            TimelineEntry(
                kind=EntryKind.command,
                timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
                content="curl -H 'Authorization: Bearer abc123'",
                command="curl -H 'Authorization: Bearer abc123'",
            )
        ]
    )

    redacted = redact_engagement(engagement)

    assert "abc123" in engagement.entries[0].content
    assert "abc123" not in redacted.entries[0].content

