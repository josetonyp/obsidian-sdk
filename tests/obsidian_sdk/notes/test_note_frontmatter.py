from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteFrontmatter(unittest.TestCase):
    """Note.frontmatter parses YAML front-matter correctly."""

    def test_root_frontmatter_has_expected_keys(self) -> None:
        note = Note(FIXTURES / "root.md")
        fm = note.frontmatter
        self.assertIn("title", fm)
        self.assertIn("tags", fm)
        self.assertEqual(fm["title"], "Root Note")

    def test_note_without_frontmatter_returns_empty_dict(self) -> None:
        note = Note(FIXTURES / "level1" / "level2" / "level3" / "note_l3.md")
        self.assertEqual(note.frontmatter, {})


if __name__ == "__main__":
    unittest.main()
