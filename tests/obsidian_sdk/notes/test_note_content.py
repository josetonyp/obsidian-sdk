from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteContent(unittest.TestCase):
    """Note.word_count and Note.body operate on content only (no frontmatter)."""

    def test_word_count_is_positive_for_non_empty_note(self) -> None:
        note = Note(FIXTURES / "root.md")
        self.assertGreater(note.word_count, 0)

    def test_body_excludes_frontmatter(self) -> None:
        note = Note(FIXTURES / "root.md")
        body = note.body
        self.assertNotIn("knowledge-base", body)
        self.assertIn("Root Note", body)

    def test_body_is_string(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        self.assertIsInstance(note.body, str)


if __name__ == "__main__":
    unittest.main()
