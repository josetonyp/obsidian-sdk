"""Spreadsheet type — spreadsheet files (xlsx, csv, ods, …)."""

from __future__ import annotations

from dataclasses import dataclass

from .vault_file import VaultFile


@dataclass
class Spreadsheet(VaultFile):
    """Spreadsheet (xlsx, csv, ods, …)."""
