from __future__ import annotations

from html import escape
from pathlib import Path

from shellscope.models.engagement import Engagement
from shellscope.models.entry import TimelineEntry
from shellscope.timeline.builder import build_timeline
from shellscope.timeline.stats import calculate_stats


def export_html(engagement: Engagement, output_file: Path) -> None:
    stats = calculate_stats(engagement.entries)
    entries = "\n".join(_render_entry(entry) for entry in build_timeline(engagement.entries))
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(engagement.name)}</title>
  <style>
    :root {{
      color-scheme: dark;
      --bg: #07100b;
      --panel: #0d1a12;
      --line: #2ea043;
      --text: #d6f5df;
      --muted: #89a894;
      --accent: #63e68a;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font: 15px/1.55 ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
    }}
    main {{ max-width: 1100px; margin: 0 auto; padding: 32px 20px 56px; }}
    header {{ border-bottom: 1px solid var(--line); margin-bottom: 24px; padding-bottom: 16px; }}
    h1, h2, h3 {{ color: var(--accent); letter-spacing: 0; }}
    .ascii {{ color: var(--line); white-space: pre; overflow-x: auto; }}
    .grid {{ display: grid; gap: 12px; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); }}
    .stat, article {{ border: 1px solid #1f6f34; background: var(--panel); border-radius: 8px; padding: 14px; }}
    .muted {{ color: var(--muted); }}
    code, pre {{ background: #030704; border: 1px solid #174c28; border-radius: 6px; }}
    pre {{ padding: 12px; overflow-x: auto; }}
    code {{ padding: 1px 4px; }}
    .meta {{ color: var(--muted); margin: 0 0 10px; }}
    .severity-critical {{ color: #fff; background: #b42318; padding: 1px 6px; border-radius: 999px; }}
    .severity-high {{ color: #ff8a8a; }}
    .severity-medium {{ color: #f7d774; }}
    .severity-low {{ color: #80d8ff; }}
    .severity-info {{ color: var(--accent); }}
  </style>
</head>
<body>
<main>
  <header>
    <pre class="ascii">ShellScope
roots in logs. signal in evidence. local only.</pre>
    <h1>{escape(engagement.name)}</h1>
    <p class="muted">Created: {escape(engagement.created_at.isoformat())}</p>
  </header>
  <section>
    <h2>Summary</h2>
    <div class="grid">
      <div class="stat"><strong>Entries</strong><br>{stats.total}</div>
      <div class="stat"><strong>Window</strong><br>{escape(stats.first_seen or "empty")}<br>{escape(stats.last_seen or "empty")}</div>
      <div class="stat"><strong>Targets</strong><br>{escape(_format_counter(stats.by_target))}</div>
      <div class="stat"><strong>Phases</strong><br>{escape(_format_counter(stats.by_phase))}</div>
      <div class="stat"><strong>Severity</strong><br>{escape(_format_counter(stats.by_severity))}</div>
    </div>
  </section>
  <section>
    <h2>Timeline</h2>
    {entries}
  </section>
</main>
</body>
</html>
"""
    output_file.write_text(html, encoding="utf-8")


def _render_entry(entry: TimelineEntry) -> str:
    command = f"<h3>Command</h3><pre>{escape(entry.command)}</pre>" if entry.command else ""
    screenshot = (
        f"<p>Screenshot: <code>{escape(entry.source)}</code></p>"
        if entry.kind.value == "screenshot" and entry.source
        else ""
    )
    evidence = ""
    if entry.content and entry.content != entry.command:
        evidence = f"<h3>Evidence</h3><pre>{escape(entry.content)}</pre>"
    elif not entry.command:
        evidence = f"<p>{escape(entry.content)}</p>"
    tags = f" tags={escape(', '.join(entry.tags))}" if entry.tags else ""
    return f"""<article>
  <h3>{escape(entry.timestamp.isoformat())}</h3>
  <p class="meta">type={escape(entry.kind.value)} severity=<span class="severity-{escape(entry.severity.value)}">{escape(entry.severity.value)}</span> target={escape(entry.target or "unassigned")} phase={escape(entry.phase or "unassigned")}{tags}</p>
  {command}
  {screenshot}
  {evidence}
</article>"""


def _format_counter(counter: dict[str, int]) -> str:
    if not counter:
        return "none"
    return ", ".join(f"{name}={count}" for name, count in sorted(counter.items()))

