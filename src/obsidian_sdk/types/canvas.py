"""Canvas type — Obsidian Canvas file (.canvas)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Canvas(VaultFile):
    """Obsidian Canvas file (.canvas)."""
