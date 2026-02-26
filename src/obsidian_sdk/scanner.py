"""Vault file-system scanner that walks a directory tree and emits typed ``VaultFile`` objects."""

from __future__ import annotations

import mimetypes
from datetime import datetime, timezone
from pathlib import Path

from .types import VaultFile


class VaultScanner:
    """Recursively scans a vault root directory and returns typed ``VaultFile`` objects.

    Hidden Obsidian internals (``IGNORED_FOLDERS``) are excluded automatically.

    Usage::

        scanner = VaultScanner(Path("/path/to/vault"))
        files = scanner.scan()   # list[VaultFile] — each entry is a concrete subtype
    """

    IGNORED_FOLDERS: frozenset[str] = frozenset({
        ".obsidian", ".trash", "templates", ".DS_Store",
    })

    def __init__(self, root: Path) -> None:
        self._root = root

    def scan(self) -> list[VaultFile]:
        """Return all non-ignored vault files sorted by path."""
        return self._collect()

    def _collect(self) -> list[VaultFile]:
        paths: list[Path] = sorted(
            p for p in self._root.rglob("*")
            if p.is_file() and not self._ignored(p)
        )
        return [self._build(p) for p in paths]

    def _ignored(self, path: Path) -> bool:
        return any(part in self.IGNORED_FOLDERS for part in path.parts)

    def _build(self, path: Path) -> VaultFile:
        stat = path.stat()
        mime, _ = mimetypes.guess_type(str(path))
        return VaultFile.classify(
            path=path,
            mime_type=mime or "application/octet-stream",
            size=stat.st_size,
            created=self._to_iso(stat.st_birthtime if hasattr(stat, "st_birthtime") else stat.st_ctime),
            modified=self._to_iso(stat.st_mtime),
        )

    @staticmethod
    def _to_iso(ts: float) -> str:
        return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
