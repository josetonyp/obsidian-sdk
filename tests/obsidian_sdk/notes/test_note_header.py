from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteHeader(unittest.TestCase):
    """Note.header returns the first H1 title."""

    def test_extracts_h1_from_root(self) -> None:
        note = Note(FIXTURES / "root.md")
        self.assertEqual(note.header, "Root Note")

    def test_extracts_h1_from_level1(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        self.assertEqual(note.header, "Level 1 Note")

    def test_extracts_h1_from_note_without_frontmatter(self) -> None:
        note = Note(FIXTURES / "level1" / "level2" / "level3" / "note_l3.md")
        self.assertEqual(note.header, "Level 3 Note")


if __name__ == "__main__":
    unittest.main()
