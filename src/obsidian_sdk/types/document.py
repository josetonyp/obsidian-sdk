"""Document type — text-based documents (docx, txt, rtf, odt, …)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Document(VaultFile):
    """Text-based document (docx, txt, rtf, odt, …)."""
