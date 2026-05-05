from __future__ import annotations

from pathlib import Path

from shellscope.models.engagement import Engagement
from shellscope.models.entry import TimelineEntry
from shellscope.reports.redaction import redact_engagement
from shellscope.timeline.builder import build_timeline
from shellscope.timeline.stats import calculate_stats


def export_markdown(engagement: Engagement, output_file: Path, *, redact: bool = False) -> None:
    if redact:
        engagement = redact_engagement(engagement)
    stats = calculate_stats(engagement.entries)
    lines = [
        f"# {engagement.name}",
        "",
        f"Created: {engagement.created_at.isoformat()}",
        "",
        "## Summary",
        "",
        f"- Entries: {stats.total}",
        f"- Window: {stats.first_seen or 'empty'} -> {stats.last_seen or 'empty'}",
        f"- Targets: {_format_counter(stats.by_target)}",
        f"- Phases: {_format_counter(stats.by_phase)}",
        f"- Severity: {_format_counter(stats.by_severity)}",
        "",
        "## Timeline",
        "",
    ]
    for entry in build_timeline(engagement.entries):
        lines.extend(_render_entry(entry))
    output_file.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def _render_entry(entry: TimelineEntry) -> list[str]:
    metadata = [
        f"type={entry.kind.value}",
        f"severity={entry.severity.value}",
    ]
    if entry.target:
        metadata.append(f"target={entry.target}")
    if entry.phase:
        metadata.append(f"phase={entry.phase}")
    if entry.tags:
        metadata.append(f"tags={', '.join(entry.tags)}")

    lines = [
        f"### {entry.timestamp.isoformat()}",
        "",
        f"- {'; '.join(metadata)}",
        "",
    ]
    if entry.command:
        lines.extend(["Command:", "", "```bash", entry.command, "```", ""])
    if entry.kind.value == "screenshot" and entry.source:
        lines.extend([f"Screenshot: `{entry.source}`", ""])
    if entry.content and entry.content != entry.command:
        lines.extend(["Evidence:", "", "```text", entry.content, "```", ""])
    elif not entry.command:
        lines.extend([entry.content, ""])
    return lines


def _format_counter(counter: dict[str, int]) -> str:
    if not counter:
        return "none"
    return ", ".join(f"{name}={count}" for name, count in sorted(counter.items()))
