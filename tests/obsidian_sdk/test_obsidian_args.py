from __future__ import annotations

import shutil
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from obsidian_sdk import Obsidian

FIXTURES = Path(__file__).parent.parent / "fixtures" / "obsidian_vault"


class TestObsidian(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = TemporaryDirectory()
        self.vault_path = Path(self.tmpdir.name) / "vault"
        shutil.copytree(FIXTURES, self.vault_path)
        self.obs = Obsidian(self.vault_path)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_create_append_prepend_and_read(self) -> None:
        path = self.obs.create("notes/new_note.md", "Hello")
        self.assertTrue(path.exists())
        self.obs.append(path, " World")
        self.obs.prepend(path, "Start ")
        content = self.obs.read(path)
        self.assertEqual(content, "Start Hello World")

    def test_search_finds_match(self) -> None:
        matches = self.obs.search("Root Note")
        self.assertTrue(any(m.path.name == "root.md" for m in matches))

    def test_tags_and_links(self) -> None:
        tags = self.obs.tags()
        self.assertIn("obsidian", tags)

        links = self.obs.links()
        self.assertTrue(any(ref.link.link_type == "wikilink" for ref in links))

    def test_properties_and_aliases(self) -> None:
        target = "root.md"
        self.obs.property_set(target, "aliases", ["Home", "Start"])
        aliases = self.obs.aliases(target)
        self.assertEqual(aliases, ["Home", "Start"])
        self.obs.property_remove(target, "aliases")
        aliases = self.obs.aliases(target)
        self.assertEqual(aliases, [])

    def test_daily_creates_note(self) -> None:
        day = date(2026, 2, 25)
        path = self.obs.daily(day=day, folder="daily")
        self.assertTrue(path.exists())
        self.assertEqual(path.name, "2026-02-25.md")

    def test_rename_move_delete(self) -> None:
        created = self.obs.create("tmp.md", "Hello")
        renamed = self.obs.rename(created, "renamed.md")
        self.assertTrue(renamed.exists())
        moved = self.obs.move(renamed, "archive")
        self.assertTrue(moved.exists())
        self.obs.delete(moved)
        self.assertFalse(moved.exists())


if __name__ == "__main__":
    unittest.main()
