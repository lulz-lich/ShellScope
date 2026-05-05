from __future__ import annotations

from pathlib import Path

from shellscope.models.engagement import Engagement
from shellscope.reports.redaction import redact_engagement
from shellscope.timeline.builder import build_timeline


def export_json(engagement: Engagement, output_file: Path, *, redact: bool = False) -> None:
    if redact:
        engagement = redact_engagement(engagement)
    normalized = engagement.model_copy(update={"entries": build_timeline(engagement.entries)})
    output_file.write_text(normalized.model_dump_json(indent=2), encoding="utf-8")
