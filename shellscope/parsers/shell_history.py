from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from shellscope.models.entry import EntryKind, Severity, TimelineEntry

BASH_EXTENDED_RE = re.compile(r"^#(?P<epoch>\d{9,})$")
ISO_PREFIX_RE = re.compile(r"^\s*(?P<ts>\d{4}-\d{2}-\d{2}[T ][^ ]+)\s+(?P<cmd>.+)$")
NUMBERED_RE = re.compile(r"^\s*\d+\s+(?P<cmd>.+)$")
ZSH_EXTENDED_RE = re.compile(r"^:\s*(?P<epoch>\d{9,}):\d+;(?P<cmd>.+)$")
FISH_CMD_RE = re.compile(r"^-\s*cmd:\s*(?P<cmd>.+)$")
FISH_WHEN_RE = re.compile(r"^\s*when:\s*(?P<epoch>\d{9,})$")


def parse_shell_history(
    path: Path,
    *,
    target: str | None = None,
    phase: str | None = None,
    severity: Severity = Severity.info,
    tags: list[str] | None = None,
) -> list[TimelineEntry]:
    """Parse common shell history formats from an explicit file path."""
    lines = path.read_text(encoding="utf-8").splitlines()
    entries: list[TimelineEntry] = []
    pending_timestamp: datetime | None = None
    pending_fish_command: str | None = None

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        fish_cmd_match = FISH_CMD_RE.match(line)
        if fish_cmd_match:
            if pending_fish_command:
                entries.append(
                    _make_entry(
                        path=path,
                        command=pending_fish_command,
                        timestamp=datetime.now(timezone.utc),
                        target=target,
                        phase=phase,
                        severity=severity,
                        tags=tags,
                    )
                )
            pending_fish_command = _unescape_fish_command(fish_cmd_match.group("cmd").strip())
            continue

        fish_when_match = FISH_WHEN_RE.match(line)
        if fish_when_match and pending_fish_command:
            entries.append(
                _make_entry(
                    path=path,
                    command=pending_fish_command,
                    timestamp=datetime.fromtimestamp(int(fish_when_match.group("epoch")), tz=timezone.utc),
                    target=target,
                    phase=phase,
                    severity=severity,
                    tags=tags,
                )
            )
            pending_fish_command = None
            continue

        bash_match = BASH_EXTENDED_RE.match(line)
        if bash_match:
            pending_timestamp = datetime.fromtimestamp(int(bash_match.group("epoch")), tz=timezone.utc)
            continue

        zsh_match = ZSH_EXTENDED_RE.match(line)
        if zsh_match:
            entries.append(
                _make_entry(
                    path=path,
                    command=zsh_match.group("cmd").strip(),
                    timestamp=datetime.fromtimestamp(int(zsh_match.group("epoch")), tz=timezone.utc),
                    target=target,
                    phase=phase,
                    severity=severity,
                    tags=tags,
                )
            )
            continue

        iso_match = ISO_PREFIX_RE.match(line)
        if iso_match:
            timestamp = _parse_iso_timestamp(iso_match.group("ts"))
            command = iso_match.group("cmd").strip()
        else:
            numbered_match = NUMBERED_RE.match(line)
            command = numbered_match.group("cmd").strip() if numbered_match else line
            timestamp = pending_timestamp or datetime.now(timezone.utc)

        pending_timestamp = None
        entries.append(
            _make_entry(
                path=path,
                command=command,
                timestamp=timestamp,
                target=target,
                phase=phase,
                severity=severity,
                tags=tags,
            )
        )

    if pending_fish_command:
        entries.append(
            _make_entry(
                path=path,
                command=pending_fish_command,
                timestamp=datetime.now(timezone.utc),
                target=target,
                phase=phase,
                severity=severity,
                tags=tags,
            )
        )

    return entries


def _parse_iso_timestamp(value: str) -> datetime:
    normalized = value.replace(" ", "T").replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _make_entry(
    *,
    path: Path,
    command: str,
    timestamp: datetime,
    target: str | None,
    phase: str | None,
    severity: Severity,
    tags: list[str] | None,
) -> TimelineEntry:
    return TimelineEntry(
        kind=EntryKind.command,
        timestamp=timestamp,
        content=command,
        command=command,
        target=target,
        phase=phase,
        severity=severity,
        tags=tags or [],
        source=str(path),
    )


def _unescape_fish_command(command: str) -> str:
    if command.startswith("'") and command.endswith("'"):
        return command[1:-1].replace("\\'", "'")
    return command
