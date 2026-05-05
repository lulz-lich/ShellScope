from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from shellscope import __version__
from shellscope.cli.ascii_art import animate_scan, print_banner, print_canopy, print_roots
from shellscope.models.engagement import Engagement
from shellscope.models.entry import EntryKind, Severity
from shellscope.parsers.shell_history import parse_shell_history
from shellscope.reports.html_report import export_html
from shellscope.reports.json_report import export_json
from shellscope.reports.markdown import export_markdown
from shellscope.reports.redaction import redact_engagement
from shellscope.storage.doctor import inspect_engagement
from shellscope.storage.json_store import JsonStore
from shellscope.timeline.builder import build_timeline
from shellscope.timeline.filters import filter_entries
from shellscope.timeline.stats import calculate_stats

app = typer.Typer(
    name="shellscope",
    help="Local evidence timeline assistant for authorized operator workflows.",
    no_args_is_help=True,
)
console = Console()
ART_ENABLED = True


def _version_callback(value: Optional[bool]) -> None:
    if value:
        console.print(f"ShellScope {__version__}")
        raise typer.Exit()


def _load_store(path: Path) -> JsonStore:
    return JsonStore(path)


def _parse_when(value: Optional[str]) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _tags_from_csv(value: Optional[str]) -> list[str]:
    if not value:
        return []
    return [tag.strip() for tag in value.split(",") if tag.strip()]


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Show ShellScope version and exit.",
    ),
    art: bool = typer.Option(
        True,
        "--art/--no-art",
        help="Show ShellScope ASCII art and short terminal animations.",
    ),
) -> None:
    """ShellScope command group."""
    global ART_ENABLED
    ART_ENABLED = art
    if art:
        print_banner(console)


def _animate(message: str) -> None:
    if ART_ENABLED:
        animate_scan(console, message)


def _severity_style(severity: Severity) -> str:
    return {
        Severity.info: "bright_green",
        Severity.low: "cyan",
        Severity.medium: "yellow",
        Severity.high: "red",
        Severity.critical: "bold white on red",
    }[severity]


def _render_stats_panel(engagement: Engagement) -> None:
    stats = calculate_stats(engagement.entries)
    body = [
        f"[bold green]entries[/bold green]: {stats.total}",
        f"[bold green]window[/bold green]: {stats.first_seen or 'empty'} -> {stats.last_seen or 'empty'}",
        f"[bold green]targets[/bold green]: {_format_counter(stats.by_target)}",
        f"[bold green]phases[/bold green]: {_format_counter(stats.by_phase)}",
        f"[bold green]severity[/bold green]: {_format_counter(stats.by_severity)}",
    ]
    console.print(Panel("\n".join(body), title="signal canopy", border_style="green"))


def _format_counter(counter: dict[str, int]) -> str:
    if not counter:
        return "none"
    return ", ".join(f"{name}={count}" for name, count in sorted(counter.items()))


@app.command()
def init(
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    name: str = typer.Option("Untitled Engagement", "--name", "-n", help="Engagement name."),
) -> None:
    """Create an empty local engagement store."""
    _animate("preparing local evidence grove")
    json_store = _load_store(store)
    if store.exists():
        raise typer.BadParameter(f"Store already exists: {store}")
    json_store.save(Engagement(name=name))
    console.print(f"[green]Created[/green] {store}")


@app.command("import-history")
def import_history(
    history_file: Path = typer.Argument(..., exists=True, readable=True, help="Shell history file to import."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    target: Optional[str] = typer.Option(None, "--target", "-t", help="Target tag for imported commands."),
    phase: Optional[str] = typer.Option(None, "--phase", "-p", help="Engagement phase tag."),
    severity: Severity = typer.Option(Severity.info, "--severity", help="Severity for imported commands."),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags."),
) -> None:
    """Import commands from an explicitly provided shell history file."""
    _animate("reading explicit history file")
    json_store = _load_store(store)
    engagement = json_store.load_or_new()
    entries = parse_shell_history(
        history_file,
        target=target,
        phase=phase,
        severity=severity,
        tags=_tags_from_csv(tags),
    )
    engagement.entries.extend(entries)
    json_store.save(engagement)
    console.print(f"[green]Imported[/green] {len(entries)} commands from {history_file}")


@app.command("add-note")
def add_note(
    text: str = typer.Argument(..., help="Note text."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    target: Optional[str] = typer.Option(None, "--target", "-t", help="Target tag."),
    phase: Optional[str] = typer.Option(None, "--phase", "-p", help="Engagement phase."),
    severity: Severity = typer.Option(Severity.info, "--severity", help="Entry severity."),
    when: Optional[str] = typer.Option(None, "--when", help="ISO timestamp. Defaults to now in UTC."),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags."),
) -> None:
    """Add a manual operator note."""
    _animate("placing note on timeline")
    json_store = _load_store(store)
    engagement = json_store.load_or_new()
    engagement.add_entry(
        kind=EntryKind.note,
        timestamp=_parse_when(when),
        content=text,
        target=target,
        phase=phase,
        severity=severity,
        tags=_tags_from_csv(tags),
    )
    json_store.save(engagement)
    console.print("[green]Added[/green] note")


@app.command("add-output")
def add_output(
    command: str = typer.Argument(..., help="Command or output label."),
    output_file: Path = typer.Argument(..., exists=True, readable=True, help="File containing command output."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    target: Optional[str] = typer.Option(None, "--target", "-t", help="Target tag."),
    phase: Optional[str] = typer.Option(None, "--phase", "-p", help="Engagement phase."),
    severity: Severity = typer.Option(Severity.info, "--severity", help="Entry severity."),
    when: Optional[str] = typer.Option(None, "--when", help="ISO timestamp. Defaults to now in UTC."),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags."),
) -> None:
    """Add a command output snippet from an explicitly provided file."""
    _animate("attaching command output evidence")
    json_store = _load_store(store)
    engagement = json_store.load_or_new()
    output = output_file.read_text(encoding="utf-8")
    engagement.add_entry(
        kind=EntryKind.command_output,
        timestamp=_parse_when(when),
        content=output,
        command=command,
        target=target,
        phase=phase,
        severity=severity,
        tags=_tags_from_csv(tags),
    )
    json_store.save(engagement)
    console.print(f"[green]Added[/green] output from {output_file}")


@app.command("add-screenshot")
def add_screenshot(
    screenshot_file: Path = typer.Argument(..., exists=True, readable=True, help="Explicit screenshot file path."),
    caption: str = typer.Argument(..., help="Screenshot caption or evidence note."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    target: Optional[str] = typer.Option(None, "--target", "-t", help="Target tag."),
    phase: Optional[str] = typer.Option(None, "--phase", "-p", help="Engagement phase."),
    severity: Severity = typer.Option(Severity.info, "--severity", help="Entry severity."),
    when: Optional[str] = typer.Option(None, "--when", help="ISO timestamp. Defaults to now in UTC."),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags."),
) -> None:
    """Record an explicitly provided screenshot path and caption."""
    _animate("recording screenshot reference")
    json_store = _load_store(store)
    engagement = json_store.load_or_new()
    engagement.add_entry(
        kind=EntryKind.screenshot,
        timestamp=_parse_when(when),
        content=caption,
        target=target,
        phase=phase,
        severity=severity,
        tags=_tags_from_csv(tags),
        source=str(screenshot_file),
    )
    json_store.save(engagement)
    console.print(f"[green]Added[/green] screenshot reference {screenshot_file}")


@app.command()
def timeline(
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    target: Optional[str] = typer.Option(None, "--target", "-t", help="Show only one target."),
    phase: Optional[str] = typer.Option(None, "--phase", "-p", help="Show only one phase."),
    severity: Optional[Severity] = typer.Option(None, "--severity", help="Show only one severity."),
    kind: Optional[EntryKind] = typer.Option(None, "--kind", help="Show only one entry kind."),
    tag: Optional[str] = typer.Option(None, "--tag", help="Show entries with this tag."),
    search: Optional[str] = typer.Option(None, "--search", help="Search content, command, and source."),
    compact: bool = typer.Option(False, "--compact", help="Hide summary panel."),
) -> None:
    """Display a chronological engagement timeline."""
    _animate("growing chronological timeline")
    engagement = _load_store(store).load()
    entries = build_timeline(
        filter_entries(
            engagement.entries,
            target=target,
            phase=phase,
            severity=severity,
            kind=kind,
            tag=tag,
            search=search,
        )
    )
    if ART_ENABLED:
        print_roots(console)
    if not compact:
        _render_stats_panel(engagement)
    table = Table(title=f"[green]{engagement.name}[/green]", border_style="green")
    table.add_column("UTC Time", style="bright_green", no_wrap=True)
    table.add_column("Type", style="green")
    table.add_column("Target", style="cyan")
    table.add_column("Phase", style="yellow")
    table.add_column("Severity", no_wrap=True)
    table.add_column("Evidence", style="white")
    for entry in entries:
        evidence = entry.command or entry.content.replace("\n", " ")
        if len(evidence) > 90:
            evidence = f"{evidence[:87]}..."
        table.add_row(
            entry.timestamp.isoformat(),
            entry.kind.value,
            entry.target or "",
            entry.phase or "",
            f"[{_severity_style(entry.severity)}]{entry.severity.value}[/]",
            evidence,
        )
    console.print(table)


@app.command()
def summary(
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
) -> None:
    """Show a compact engagement summary."""
    _animate("counting evidence rings")
    engagement = _load_store(store).load()
    if ART_ENABLED:
        print_canopy(console)
    _render_stats_panel(engagement)


@app.command()
def doctor(
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
) -> None:
    """Inspect the local store for documentation quality issues."""
    _animate("checking local evidence health")
    engagement = _load_store(store).load()
    result = inspect_engagement(engagement)
    title = "doctor: ok" if result.ok else "doctor: attention"
    lines: list[str] = []
    for note in result.notes:
        lines.append(f"[green]+[/green] {note}")
    for warning in result.warnings:
        lines.append(f"[yellow]![/yellow] {warning}")
    for error in result.errors:
        lines.append(f"[red]x[/red] {error}")
    console.print(Panel("\n".join(lines), title=title, border_style="green" if result.ok else "red"))
    if not result.ok:
        raise typer.Exit(code=1)


@app.command("export-md")
def export_md(
    output_file: Path = typer.Argument(..., help="Markdown report path."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    redact: bool = typer.Option(False, "--redact", help="Redact common secret patterns in the exported report."),
) -> None:
    """Export the timeline as Markdown."""
    _animate("rendering markdown report")
    engagement = _load_store(store).load()
    export_markdown(engagement, output_file, redact=redact)
    console.print(f"[green]Exported[/green] {output_file}")


@app.command("export-json")
def export_json_command(
    output_file: Path = typer.Argument(..., help="JSON report path."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    redact: bool = typer.Option(False, "--redact", help="Redact common secret patterns in the exported report."),
) -> None:
    """Export the timeline as normalized JSON."""
    _animate("rendering json evidence bundle")
    engagement = _load_store(store).load()
    export_json(engagement, output_file, redact=redact)
    console.print(f"[green]Exported[/green] {output_file}")


@app.command("export-html")
def export_html_command(
    output_file: Path = typer.Argument(..., help="HTML report path."),
    store: Path = typer.Option(Path("shellscope.json"), "--store", "-s", help="Local ShellScope JSON store."),
    redact: bool = typer.Option(False, "--redact", help="Redact common secret patterns in the exported report."),
) -> None:
    """Export the timeline as a self-contained HTML report."""
    _animate("rendering html evidence canopy")
    engagement = _load_store(store).load()
    if redact:
        engagement = redact_engagement(engagement)
    export_html(engagement, output_file)
    console.print(f"[green]Exported[/green] {output_file}")


@app.command()
def art() -> None:
    """Show ShellScope ASCII art."""
    print_canopy(console)
    print_roots(console)
    animate_scan(console, "calibrating local signal", cycles=2)
    console.print("[bold green]ShellScope online.[/bold green] [dim]local documentation mode[/dim]")


if __name__ == "__main__":
    app()
