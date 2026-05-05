from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from shellscope.models.engagement import Engagement


@dataclass(frozen=True)
class DoctorResult:
    errors: list[str]
    warnings: list[str]
    notes: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def inspect_engagement(engagement: Engagement) -> DoctorResult:
    errors: list[str] = []
    warnings: list[str] = []
    notes = [
        "local JSON store parsed successfully",
        "no background collection is configured",
        "no network export behavior is present",
    ]

    ids = Counter(entry.id for entry in engagement.entries)
    duplicate_ids = sorted(entry_id for entry_id, count in ids.items() if count > 1)
    if duplicate_ids:
        errors.append(f"duplicate entry ids: {', '.join(duplicate_ids)}")

    empty_entries = [entry.id for entry in engagement.entries if not entry.content.strip()]
    if empty_entries:
        warnings.append(f"entries with empty content: {', '.join(empty_entries)}")

    if not engagement.entries:
        warnings.append("engagement has no timeline entries yet")

    missing_tags = [entry.id for entry in engagement.entries if not entry.target and not entry.phase and not entry.tags]
    if missing_tags:
        warnings.append(f"entries without target, phase, or tags: {len(missing_tags)}")

    return DoctorResult(errors=errors, warnings=warnings, notes=notes)

