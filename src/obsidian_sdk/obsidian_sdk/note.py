from __future__ import annotations

from pathlib import Path

from .parsers.markdown import MarkdownParser
from .types import Link, Tag

_parser = MarkdownParser()


class Note:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        if not self._path.exists():
            raise FileNotFoundError(self._path)

    @property
    def path(self) -> Path:
        return self._path

    # --- Read-only properties (lazy, no cache — files may change) ------------

    @property
    def frontmatter(self) -> dict:
        return _parser.load_frontmatter(self._path)

    @property
    def tags(self) -> list[Tag]:
        return _parser.extract_tags(self._path)

    @property
    def links(self) -> list[Link]:
        return _parser.extract_links(self._path)

    @property
    def header(self) -> str | None:
        return _parser.get_header(self._path)

    @property
    def word_count(self) -> int:
        return _parser.word_count(self._path)

    @property
    def body(self) -> str:
        return _parser.extract_text(self._path)

    # --- Write operations (atomic) -------------------------------------------

    def update_frontmatter(self, data: dict, merge: bool = True) -> None:
        _parser.save_frontmatter(self._path, data, merge=merge)

    def update_header(self, title: str) -> None:
        _parser.set_header(self._path, title)

    def __repr__(self) -> str:
        return f"Note({self._path})"
