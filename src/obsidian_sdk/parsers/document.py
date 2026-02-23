from __future__ import annotations

from pathlib import Path

from .base import FileParser

_DOC_SUFFIXES = {".docx", ".doc"}


class DocumentParser(FileParser):
    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in _DOC_SUFFIXES

    def extract_text(self, path: Path) -> str:
        try:
            from docx import Document
        except ImportError as e:
            raise ImportError(
                "Document parsing requires 'python-docx'. "
                "Install with: pip install 'obsidian-sdk[docs]'"
            ) from e
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
