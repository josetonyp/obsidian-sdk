"""PDF type — PDF document (.pdf)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class PDF(VaultFile):
    """PDF document."""
