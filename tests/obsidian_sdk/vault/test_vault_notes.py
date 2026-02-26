from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note, Vault

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"

EXPECTED_MD_NAMES = {n for n in {
    "root.md", "note_l1.md", "note_l2.md", "note_l3.md",
}}


class TestVaultNotes(unittest.TestCase):
    """Vault.notes() returns only markdown Note objects."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_returns_only_markdown_files(self) -> None:
        notes = self.vault.notes()
        for note in notes:
            with self.subTest(file=note.path.name):
                self.assertIn(note.path.suffix.lower(), {".md", ".markdown"})

    def test_expected_note_count(self) -> None:
        self.assertEqual(len(self.vault.notes()), len(EXPECTED_MD_NAMES))

    def test_returns_note_instances(self) -> None:
        for note in self.vault.notes():
            self.assertIsInstance(note, Note)


if __name__ == "__main__":
    unittest.main()
