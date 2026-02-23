from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class FileParser(ABC):
    @abstractmethod
    def can_parse(self, path: Path) -> bool: ...

    @abstractmethod
    def extract_text(self, path: Path) -> str: ...
