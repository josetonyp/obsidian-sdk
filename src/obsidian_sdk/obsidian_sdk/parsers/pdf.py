from __future__ import annotations

from pathlib import Path

from .base import FileParser


class PDFParser(FileParser):
    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() == ".pdf"

    def extract_text(self, path: Path) -> str:
        try:
            import pdfplumber
        except ImportError as e:
            raise ImportError(
                "PDF parsing requires 'pdfplumber'. "
                "Install with: pip install 'obsidian-sdk[pdf]'"
            ) from e
        with pdfplumber.open(path) as pdf:
            return "\n".join(
                page.extract_text() or "" for page in pdf.pages
            )
