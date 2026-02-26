from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from obsidian_sdk import Note

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestNoteWriteOperations(unittest.TestCase):
    """Write operations on copies in a temp directory."""

    def setUp(self) -> None:
        self._tmpdir = Path(tempfile.mkdtemp())
        shutil.copy(FIXTURES / "root.md", self._tmpdir / "root.md")
        shutil.copy(
            FIXTURES / "level1" / "level2" / "level3" / "note_l3.md",
            self._tmpdir / "note_l3.md",
        )

    def tearDown(self) -> None:
        shutil.rmtree(self._tmpdir)

    def test_update_frontmatter_merge(self) -> None:
        note = Note(self._tmpdir / "root.md")
        note.update_frontmatter({"status": "draft"})
        fm = Note(self._tmpdir / "root.md").frontmatter
        self.assertEqual(fm["status"], "draft")
        self.assertIn("tags", fm)  # existing keys preserved

    def test_update_frontmatter_replace(self) -> None:
        note = Note(self._tmpdir / "root.md")
        note.update_frontmatter({"status": "done"}, merge=False)
        fm = Note(self._tmpdir / "root.md").frontmatter
        self.assertEqual(fm["status"], "done")
        self.assertNotIn("tags", fm)

    def test_update_header_replaces_existing_h1(self) -> None:
        note = Note(self._tmpdir / "root.md")
        note.update_header("Updated Title")
        self.assertEqual(
            Note(self._tmpdir / "root.md").header, "Updated Title")

    def test_update_header_adds_h1_when_missing(self) -> None:
        path = self._tmpdir / "note_l3.md"
        path.write_text("No header here.\n", encoding="utf-8")
        note = Note(path)
        note.update_header("New Header")
        self.assertEqual(Note(path).header, "New Header")


if __name__ == "__main__":
    unittest.main()
