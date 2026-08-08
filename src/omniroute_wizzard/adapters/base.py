from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path


class Adapter(ABC):
    name = "base"

    @abstractmethod
    def render(self, client_cfg: dict, endpoint: dict) -> dict[str, str]:
        """Return mapping relative_path -> file content."""

    def doctor(self, client_cfg: dict, endpoint: dict) -> list[str]:
        return []
