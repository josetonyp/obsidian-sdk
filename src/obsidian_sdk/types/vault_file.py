"""Base VaultFile dataclass and its classify factory."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


_SPREADSHEET_MIMES: frozenset[str] = frozenset({
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.oasis.opendocument.spreadsheet",
    "text/csv",
})
_DOCUMENT_MIMES: frozenset[str] = frozenset({
    "text/plain",
    "application/rtf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.oasis.opendocument.text",
})


@dataclass
class VaultFile:
    """Base representation of a file discovered in an Obsidian vault.

    Unrecognised file types are returned as plain ``VaultFile`` instances.
    All known types are returned as a more specific subclass — use
    ``isinstance`` checks to branch on file kind.

    Usage::

        files = VaultScanner(root).scan()
        notes = [f for f in files if isinstance(f, Note)]
    """

    path: Path
    mime_type: str
    size: int
    created: str   # ISO 8601 UTC
    modified: str  # ISO 8601 UTC

    @property
    def file_name(self) -> str:
        """File name with extension (e.g. ``note.md``)."""
        return self.path.name

    @classmethod
    def classify(cls, *, path: Path, mime_type: str, size: int, created: str, modified: str) -> "VaultFile":
        """Return the most specific ``VaultFile`` subclass for *path*.

        Classification priority:
        1. File extension (``.md``, ``.canvas``, ``.pdf``)
        2. MIME-type prefix (``image/``, ``audio/``, ``video/``)
        3. MIME-type membership in the spreadsheet / document sets
        4. Falls back to a plain ``VaultFile`` for anything else.
        """
        # Lazy imports avoid circular dependencies between sibling modules.
        from .audio import Audio
        from .canvas import Canvas
        from .document import Document
        from .image import Image
        from .note import Note
        from .pdf import PDF
        from .spreadsheet import Spreadsheet
        from .video import Video

        kwargs = dict(path=path, mime_type=mime_type, size=size, created=created, modified=modified)
        suffix = path.suffix.lower()
        if suffix == ".md":
            return Note(path, mime_type=mime_type, size=size, created=created, modified=modified)
        if suffix == ".canvas":
            return Canvas(**kwargs)
        if suffix == ".pdf":
            return PDF(**kwargs)
        if mime_type.startswith("image/"):
            return Image(**kwargs)
        if mime_type.startswith("audio/"):
            return Audio(**kwargs)
        if mime_type.startswith("video/"):
            return Video(**kwargs)
        if mime_type in _SPREADSHEET_MIMES:
            return Spreadsheet(**kwargs)
        if mime_type in _DOCUMENT_MIMES:
            return Document(**kwargs)
        return cls(**kwargs)
