from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note
from obsidian_sdk.types import Tag

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteTags(unittest.TestCase):
    """Note.tags extracts inline and frontmatter tags."""

    def test_frontmatter_tags_extracted(self) -> None:
        note = Note(FIXTURES / "root.md")
        tag_names = {t.name for t in note.tags}
        self.assertIn("knowledge-base", tag_names)
        self.assertIn("obsidian", tag_names)

    def test_frontmatter_tags_have_correct_source(self) -> None:
        note = Note(FIXTURES / "root.md")
        fm_tags = [t for t in note.tags if t.source == "frontmatter"]
        self.assertTrue(len(fm_tags) > 0)

    def test_inline_tags_extracted(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        tag_names = {t.name for t in note.tags}
        self.assertIn("testing", tag_names)
        self.assertIn("obsidian", tag_names)

    def test_inline_tags_have_correct_source(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        inline_tags = [t for t in note.tags if t.source == "inline"]
        self.assertTrue(len(inline_tags) > 0)

    def test_combined_frontmatter_and_inline_tags(self) -> None:
        note = Note(FIXTURES / "level1" / "level2" / "note_l2.md")
        tag_names = {t.name for t in note.tags}
        self.assertIn("testing", tag_names)
        self.assertIn("python", tag_names)

    def test_note_with_no_tags_returns_empty_list(self) -> None:
        note = Note(FIXTURES / "level1" / "level2" / "level3" / "note_l3.md")
        self.assertEqual(note.tags, [])

    def test_tags_are_tag_instances(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        for tag in note.tags:
            self.assertIsInstance(tag, Tag)


if __name__ == "__main__":
    unittest.main()
