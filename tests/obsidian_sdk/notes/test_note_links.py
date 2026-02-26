from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteLinks(unittest.TestCase):
    """Note.links extracts [[wikilinks]] and [md](links)."""

    def test_wikilink_extracted(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        wikilinks = [l for l in note.links if l.link_type == "wikilink"]
        targets = {l.target for l in wikilinks}
        self.assertIn("note_l2", targets)

    def test_markdown_link_extracted(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        md_links = [l for l in note.links if l.link_type == "markdown"]
        targets = {l.target for l in md_links}
        self.assertTrue(any("docs.python.org" in t for t in targets))

    def test_both_link_types_in_root(self) -> None:
        note = Note(FIXTURES / "root.md")
        types = {l.link_type for l in note.links}
        self.assertIn("wikilink", types)
        self.assertIn("markdown", types)

    def test_note_with_no_links_returns_empty_list(self) -> None:
        note = Note(FIXTURES / "level1" / "level2" / "level3" / "note_l3.md")
        self.assertEqual(note.links, [])

    def test_link_line_numbers_are_positive(self) -> None:
        note = Note(FIXTURES / "level1" / "note_l1.md")
        for link in note.links:
            with self.subTest(target=link.target):
                self.assertGreater(link.line, 0)


if __name__ == "__main__":
    unittest.main()
