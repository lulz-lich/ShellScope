from __future__ import annotations

import re

from shellscope.models.engagement import Engagement

REDACTION_PATTERNS = [
    re.compile(r"(?i)(authorization:\s*bearer\s+)[A-Za-z0-9._~+/=-]+"),
    re.compile(r"(?i)(api[_-]?key\s*[=:]\s*)['\"]?[^'\"\s]+"),
    re.compile(r"(?i)(token\s*[=:]\s*)['\"]?[^'\"\s]+"),
    re.compile(r"(?i)(password\s*[=:]\s*)['\"]?[^'\"\s]+"),
    re.compile(r"(?i)(secret\s*[=:]\s*)['\"]?[^'\"\s]+"),
]


def redact_text(value: str) -> str:
    redacted = value
    for pattern in REDACTION_PATTERNS:
        redacted = pattern.sub(r"\1[REDACTED]", redacted)
    return redacted


def redact_engagement(engagement: Engagement) -> Engagement:
    entries = []
    for entry in engagement.entries:
        entries.append(
            entry.model_copy(
                update={
                    "content": redact_text(entry.content),
                    "command": redact_text(entry.command) if entry.command else None,
                }
            )
        )
    return engagement.model_copy(update={"entries": entries})

