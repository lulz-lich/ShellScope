from __future__ import annotations

from collections.abc import Iterable

from shellscope.models.entry import EntryKind, Severity, TimelineEntry


def filter_entries(
    entries: Iterable[TimelineEntry],
    *,
    target: str | None = None,
    phase: str | None = None,
    severity: Severity | None = None,
    kind: EntryKind | None = None,
    tag: str | None = None,
    search: str | None = None,
) -> list[TimelineEntry]:
    filtered = list(entries)
    if target:
        filtered = [entry for entry in filtered if _same(entry.target, target)]
    if phase:
        filtered = [entry for entry in filtered if _same(entry.phase, phase)]
    if severity:
        filtered = [entry for entry in filtered if entry.severity == severity]
    if kind:
        filtered = [entry for entry in filtered if entry.kind == kind]
    if tag:
        filtered = [entry for entry in filtered if any(_same(item, tag) for item in entry.tags)]
    if search:
        needle = search.casefold()
        filtered = [
            entry
            for entry in filtered
            if needle in entry.content.casefold()
            or (entry.command and needle in entry.command.casefold())
            or (entry.source and needle in entry.source.casefold())
        ]
    return filtered


def _same(value: str | None, expected: str) -> bool:
    return bool(value) and value.casefold() == expected.casefold()

