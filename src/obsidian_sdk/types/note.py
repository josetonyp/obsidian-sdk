from __future__ import annotations

import mimetypes
from datetime import datetime, timezone
from pathlib import Path

from ..parsers.markdown import MarkdownParser
from .link import Link
from .tag import Tag
from .vault_file import VaultFile

_parser = MarkdownParser()


def _to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


class Note(VaultFile):
    def __init__(
        self,
        path: str | Path,
        *,
        mime_type: str | None = None,
        size: int | None = None,
        created: str | None = None,
        modified: str | None = None,
    ) -> None:
        p = Path(path)
        if mime_type is None:
            # User-facing constructor: read stats from the filesystem.
            if not p.exists():
                raise FileNotFoundError(p)
            stat = p.stat()
            mime, _ = mimetypes.guess_type(str(p))
            mime_type = mime or "text/markdown"
            size = stat.st_size
            created = _to_iso(stat.st_birthtime if hasattr(stat, "st_birthtime") else stat.st_ctime)
            modified = _to_iso(stat.st_mtime)
        super().__init__(
            path=p,
            mime_type=mime_type,
            size=size,
            created=created,
            modified=modified,
        )

    # --- Read-only properties (lazy, no cache — files may change) ------------

    @property
    def frontmatter(self) -> dict:
        return _parser.load_frontmatter(self.path)

    @property
    def tags(self) -> list[Tag]:
        return _parser.extract_tags(self.path)

    @property
    def links(self) -> list[Link]:
        return _parser.extract_links(self.path)

    @property
    def header(self) -> str | None:
        return _parser.get_header(self.path)

    @property
    def word_count(self) -> int:
        return _parser.word_count(self.path)

    @property
    def body(self) -> str:
        return _parser.extract_text(self.path)

    # --- Write operations (atomic) -------------------------------------------

    def update_frontmatter(self, data: dict, merge: bool = True) -> None:
        _parser.save_frontmatter(self.path, data, merge=merge)

    def update_header(self, title: str) -> None:
        _parser.set_header(self.path, title)

    def __repr__(self) -> str:
        return f"Note({self.path})"
