from datetime import datetime, timezone
from pathlib import Path

from shellscope.models.engagement import Engagement
from shellscope.models.entry import EntryKind, TimelineEntry
from shellscope.reports.html_report import export_html
from shellscope.reports.json_report import export_json
from shellscope.reports.markdown import export_markdown


def _engagement() -> Engagement:
    return Engagement(
        name="Report Test",
        entries=[
            TimelineEntry(
                kind=EntryKind.command,
                timestamp=datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc),
                content="token=abc123",
                command="token=abc123",
                target="app01",
                phase="validation",
            )
        ],
    )


def test_markdown_export_can_redact(tmp_path: Path) -> None:
    output = tmp_path / "report.md"

    export_markdown(_engagement(), output, redact=True)

    text = output.read_text(encoding="utf-8")
    assert "token=[REDACTED]" in text
    assert "abc123" not in text


def test_json_export_can_redact(tmp_path: Path) -> None:
    output = tmp_path / "report.json"

    export_json(_engagement(), output, redact=True)

    text = output.read_text(encoding="utf-8")
    assert "token=[REDACTED]" in text
    assert "abc123" not in text


def test_html_export_renders_report(tmp_path: Path) -> None:
    output = tmp_path / "report.html"

    export_html(_engagement(), output)

    text = output.read_text(encoding="utf-8")
    assert "<!doctype html>" in text
    assert "Report Test" in text

