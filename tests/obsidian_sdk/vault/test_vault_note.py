from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note, Vault

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestVaultNote(unittest.TestCase):
    """Vault.note() retrieves a single Note by path."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_lookup_by_relative_path(self) -> None:
        note = self.vault.note("root.md")
        self.assertIsInstance(note, Note)
        self.assertEqual(note.path.name, "root.md")

    def test_lookup_by_absolute_path(self) -> None:
        note = self.vault.note(FIXTURES / "root.md")
        self.assertEqual(note.path.name, "root.md")

    def test_raises_for_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            self.vault.note("does_not_exist.md")


if __name__ == "__main__":
    unittest.main()
