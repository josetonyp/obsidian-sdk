"""Video type — video files (mp4, mkv, mov, avi, …)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Video(VaultFile):
    """Video file (mp4, mkv, mov, avi, …)."""
