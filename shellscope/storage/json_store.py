from __future__ import annotations

from pathlib import Path

from shellscope.models.engagement import Engagement


class JsonStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> Engagement:
        if not self.path.exists():
            raise FileNotFoundError(f"ShellScope store does not exist: {self.path}")
        return Engagement.model_validate_json(self.path.read_text(encoding="utf-8"))

    def load_or_new(self) -> Engagement:
        if not self.path.exists():
            return Engagement()
        return self.load()

    def save(self, engagement: Engagement) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(engagement.model_dump_json(indent=2), encoding="utf-8")

