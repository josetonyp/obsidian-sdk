"""Image type — image files (png, jpg, gif, svg, webp, …)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Image(VaultFile):
    """Image file (png, jpg, gif, svg, webp, …)."""
