from __future__ import annotations

import mimetypes
from datetime import datetime, timezone
from pathlib import Path

from .types import VaultFile


class VaultScanner:
    IGNORED_FOLDERS: frozenset[str] = frozenset({
        ".obsidian", ".trash", "templates", ".DS_Store",
    })

    def __init__(self, root: Path) -> None:
        self._root = root

    def scan(self) -> list[VaultFile]:
        return [self._build(p) for p in self._collect()]

    def _collect(self) -> list[Path]:
        paths: list[Path] = []
        for p in self._root.rglob("*"):
            if p.is_file() and not self._ignored(p):
                paths.append(p)
        return sorted(paths)

    def _ignored(self, path: Path) -> bool:
        return any(part in self.IGNORED_FOLDERS for part in path.parts)

    def _build(self, path: Path) -> VaultFile:
        stat = path.stat()
        mime, _ = mimetypes.guess_type(str(path))
        return VaultFile(
            path=path,
            file_type=mime or "application/octet-stream",
            size=stat.st_size,
            created=self._to_iso(stat.st_birthtime if hasattr(stat, "st_birthtime") else stat.st_ctime),
            modified=self._to_iso(stat.st_mtime),
        )

    @staticmethod
    def _to_iso(ts: float) -> str:
        return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
