"""Audio type — audio files (mp3, wav, ogg, m4a, …)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Audio(VaultFile):
    """Audio file (mp3, wav, ogg, m4a, …)."""
