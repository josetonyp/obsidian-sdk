from __future__ import annotations

from .obsidian import LinkRef, Obsidian, SearchMatch

# Backward compatibility: keep local.py as a re-export layer.
LocalVaultCLI = Obsidian

__all__ = ["LocalVaultCLI", "Obsidian", "SearchMatch", "LinkRef"]
