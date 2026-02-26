from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path

from obsidian_sdk import Note, Vault
from obsidian_sdk.types import Audio, Document, Image, PDF, Spreadsheet, Video

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"

EXPECTED_FILE_NAMES = {
    "root.md",
    "note_l1.md",
    "note_l2.md",
    "note_l3.md",
    "01_introduction.pdf",
    "Screenshot 2026-02-12 at 12.41.26.png",
    "asset.txt",
    "file_example_MP3_700KB.mp3",
    "file_example_MP4_480_1_5MG.mp4",
    "parrot.avif",
    "Spreadsheet_Template.xlsx",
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
                self.assertIsInstance(vf.mime_type, str)
                self.assertTrue(len(vf.mime_type) > 0)
                datetime.fromisoformat(vf.created)
                datetime.fromisoformat(vf.modified)

    def test_markdown_files_have_correct_mime(self) -> None:
        md_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".md"]
        for vf in md_files:
            with self.subTest(file=vf.path.name):
                self.assertEqual(vf.mime_type, "text/markdown")

    def test_results_are_sorted(self) -> None:
        files = self.vault.scan()
        paths = [vf.path for vf in files]
        self.assertEqual(paths, sorted(paths))

    # --- typed subclass tests ---

    def test_md_files_are_note_instances(self) -> None:
        md_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".md"]
        self.assertGreater(len(md_files), 0)
        for vf in md_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Note)

    def test_pdf_files_are_pdf_instances(self) -> None:
        pdf_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".pdf"]
        self.assertGreater(len(pdf_files), 0)
        for vf in pdf_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, PDF)

    def test_png_files_are_image_instances(self) -> None:
        png_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".png"]
        self.assertGreater(len(png_files), 0)
        for vf in png_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Image)

    def test_txt_files_are_document_instances(self) -> None:
        txt_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".txt"]
        self.assertGreater(len(txt_files), 0)
        for vf in txt_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Document)

    def test_mp3_files_are_audio_instances(self) -> None:
        mp3_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".mp3"]
        self.assertGreater(len(mp3_files), 0)
        for vf in mp3_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Audio)

    def test_mp4_files_are_video_instances(self) -> None:
        mp4_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".mp4"]
        self.assertGreater(len(mp4_files), 0)
        for vf in mp4_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Video)

    def test_avif_files_are_image_instances(self) -> None:
        avif_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".avif"]
        self.assertGreater(len(avif_files), 0)
        for vf in avif_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Image)

    def test_xlsx_files_are_spreadsheet_instances(self) -> None:
        xlsx_files = [vf for vf in self.vault.scan() if vf.path.suffix == ".xlsx"]
        self.assertGreater(len(xlsx_files), 0)
        for vf in xlsx_files:
            with self.subTest(file=vf.path.name):
                self.assertIsInstance(vf, Spreadsheet)


if __name__ == "__main__":
    unittest.main()
