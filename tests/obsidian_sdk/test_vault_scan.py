from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path

from obsidian_sdk import Vault

FIXTURES = Path(__file__).parent.parent / "fixtures" / "obsidian_vault"

EXPECTED_FILE_NAMES = {
    "root.md",
    "note_l1.md",
    "01_introduction.pdf",
    "Screenshot 2026-02-12 at 12.41.26.png",
    "note_l2.md",
    "note_l3.md",
    "asset.txt",
}


class TestVaultScan(unittest.TestCase):
    """Vault.scan() returns VaultFile objects for all eligible files."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_returns_expected_file_count(self) -> None:
        files = self.vault.scan()
        self.assertEqual(len(files), len(EXPECTED_FILE_NAMES))

    def test_excludes_obsidian_system_folder(self) -> None:
        names = {vf.path.name for vf in self.vault.scan()}
        self.assertNotIn("ignored.md", names)

    def test_returns_expected_file_names(self) -> None:
        names = {vf.path.name for vf in self.vault.scan()}
        self.assertEqual(names, EXPECTED_FILE_NAMES)

    def test_each_file_has_valid_metadata(self) -> None:
        for vf in self.vault.scan():
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf.size, int)
                self.assertGreaterEqual(vf.size, 0)
                self.assertIsInstance(vf.file_type, str)
                self.assertTrue(len(vf.file_type) > 0)
                datetime.fromisoformat(vf.created)
                datetime.fromisoformat(vf.modified)

    def test_markdown_files_have_correct_mime(self) -> None:
        md_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".md"]
        for vf in md_files:
            with self.subTest(file=vf.path.name):
                self.assertEqual(vf.file_type, "text/markdown")

    def test_results_are_sorted(self) -> None:
        files = self.vault.scan()
        paths = [vf.path for vf in files]
        self.assertEqual(paths, sorted(paths))


if __name__ == "__main__":
    unittest.main()
