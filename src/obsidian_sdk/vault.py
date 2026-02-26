from __future__ import annotations

from pathlib import Path

from .health import find_orphans
from .types.note import Note
from .parsers import DocumentParser, ImageParser, MarkdownParser, PDFParser
from .parsers.base import FileParser
from .scanner import VaultScanner
from .types import VaultFile


class Vault:
    def __init__(self, root: str | Path) -> None:
        self._root = Path(root).expanduser().resolve()
        if not self._root.is_dir():
            raise NotADirectoryError(self._root)
        self._scanner = VaultScanner(self._root)
        self._parsers: list[FileParser] = [
            MarkdownParser(),
            PDFParser(),
            DocumentParser(),
            ImageParser(),
        ]

    @property
    def root(self) -> Path:
        return self._root

    # --- Discovery ------------------------------------------------------------

    def scan(self) -> list[VaultFile]:
        return self._scanner.scan()

    def notes(self) -> list[Note]:
        return [Note(vf.path) for vf in self.scan() if vf.path.suffix.lower() in {".md", ".markdown"}]

    def note(self, path: str | Path) -> Note:
        p = Path(path)
        if not p.is_absolute():
            p = self._root / p
        return Note(p)

    # --- Tags index -----------------------------------------------------------

    def tags(self) -> dict[str, list[VaultFile]]:
        index: dict[str, list[VaultFile]] = {}
        files_by_path = {vf.path: vf for vf in self.scan()}
        for note in self.notes():
            vf = files_by_path.get(note.path)
            if vf is None:
                continue
            for tag in note.tags:
                index.setdefault(tag.name, []).append(vf)
        return index

    # --- Health ---------------------------------------------------------------

    def orphans(self) -> list[VaultFile]:
        return find_orphans(self.scan(), self.notes())

    # --- Multi-format parsing -------------------------------------------------

    def parse_file(self, path: str | Path) -> str:
        p = Path(path)
        if not p.is_absolute():
            p = self._root / p
        for parser in self._parsers:
            if parser.can_parse(p):
                return parser.extract_text(p)
        raise ValueError(f"No parser available for: {p.suffix!r}")
