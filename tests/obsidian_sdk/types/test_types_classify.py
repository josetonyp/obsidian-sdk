"""Unit tests for VaultFile.classify()."""

from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Note
from obsidian_sdk.types import (
    Audio,
    Canvas,
    Document,
    Image,
    PDF,
    Spreadsheet,
    VaultFile,
    Video,
)

_COMMON = dict(size=0, created="2024-01-01T00:00:00+00:00", modified="2024-01-01T00:00:00+00:00")


def _classify(filename: str, mime: str) -> VaultFile:
    return VaultFile.classify(path=Path(filename), mime_type=mime, **_COMMON)


class TestClassifyByExtension(unittest.TestCase):
    """Extension-based classification takes priority over MIME type."""

    def test_md_returns_note(self) -> None:
        self.assertIsInstance(_classify("note.md", "text/plain"), Note)

    def test_canvas_returns_canvas(self) -> None:
        self.assertIsInstance(_classify("board.canvas", "application/octet-stream"), Canvas)

    def test_pdf_returns_pdf(self) -> None:
        self.assertIsInstance(_classify("doc.pdf", "application/octet-stream"), PDF)

    def test_md_uppercase_extension_returns_note(self) -> None:
        self.assertIsInstance(_classify("NOTE.MD", "text/plain"), Note)

    def test_canvas_uppercase_extension_returns_canvas(self) -> None:
        self.assertIsInstance(_classify("BOARD.CANVAS", "application/octet-stream"), Canvas)


class TestClassifyByMimeImage(unittest.TestCase):
    """image/* MIME types return Image."""

    def test_png_returns_image(self) -> None:
        self.assertIsInstance(_classify("photo.png", "image/png"), Image)

    def test_jpeg_returns_image(self) -> None:
        self.assertIsInstance(_classify("photo.jpg", "image/jpeg"), Image)

    def test_svg_returns_image(self) -> None:
        self.assertIsInstance(_classify("icon.svg", "image/svg+xml"), Image)

    def test_webp_returns_image(self) -> None:
        self.assertIsInstance(_classify("photo.webp", "image/webp"), Image)


class TestClassifyByMimeAudio(unittest.TestCase):
    """audio/* MIME types return Audio."""

    def test_mp3_returns_audio(self) -> None:
        self.assertIsInstance(_classify("track.mp3", "audio/mpeg"), Audio)

    def test_ogg_returns_audio(self) -> None:
        self.assertIsInstance(_classify("track.ogg", "audio/ogg"), Audio)

    def test_wav_returns_audio(self) -> None:
        self.assertIsInstance(_classify("sound.wav", "audio/wav"), Audio)


class TestClassifyByMimeVideo(unittest.TestCase):
    """video/* MIME types return Video."""

    def test_mp4_returns_video(self) -> None:
        self.assertIsInstance(_classify("clip.mp4", "video/mp4"), Video)

    def test_mkv_returns_video(self) -> None:
        self.assertIsInstance(_classify("clip.mkv", "video/x-matroska"), Video)

    def test_mov_returns_video(self) -> None:
        self.assertIsInstance(_classify("clip.mov", "video/quicktime"), Video)


class TestClassifySpreadsheet(unittest.TestCase):
    """Spreadsheet MIME set returns Spreadsheet."""

    def test_csv_returns_spreadsheet(self) -> None:
        self.assertIsInstance(_classify("data.csv", "text/csv"), Spreadsheet)

    def test_xlsx_returns_spreadsheet(self) -> None:
        self.assertIsInstance(
            _classify(
                "sheet.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ),
            Spreadsheet,
        )

    def test_xls_returns_spreadsheet(self) -> None:
        self.assertIsInstance(_classify("sheet.xls", "application/vnd.ms-excel"), Spreadsheet)

    def test_ods_returns_spreadsheet(self) -> None:
        self.assertIsInstance(
            _classify("sheet.ods", "application/vnd.oasis.opendocument.spreadsheet"),
            Spreadsheet,
        )


class TestClassifyDocument(unittest.TestCase):
    """Document MIME set returns Document."""

    def test_txt_returns_document(self) -> None:
        self.assertIsInstance(_classify("readme.txt", "text/plain"), Document)

    def test_docx_returns_document(self) -> None:
        self.assertIsInstance(
            _classify(
                "letter.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ),
            Document,
        )

    def test_rtf_returns_document(self) -> None:
        self.assertIsInstance(_classify("letter.rtf", "application/rtf"), Document)

    def test_odt_returns_document(self) -> None:
        self.assertIsInstance(
            _classify("letter.odt", "application/vnd.oasis.opendocument.text"),
            Document,
        )


class TestClassifyFallback(unittest.TestCase):
    """Unknown file types fall back to the base VaultFile."""

    def test_unknown_extension_returns_vault_file(self) -> None:
        result = _classify("archive.zip", "application/zip")
        self.assertIs(type(result), VaultFile)

    def test_octet_stream_returns_vault_file(self) -> None:
        result = _classify("binary.bin", "application/octet-stream")
        self.assertIs(type(result), VaultFile)


class TestClassifyFieldsPreserved(unittest.TestCase):
    """classify() copies all fields onto the returned instance."""

    def test_all_fields_set_correctly(self) -> None:
        path = Path("my_note.md")
        result = VaultFile.classify(
            path=path,
            mime_type="text/markdown",
            size=42,
            created="2024-06-01T12:00:00+00:00",
            modified="2024-07-01T08:00:00+00:00",
        )
        self.assertIsInstance(result, Note)
        self.assertEqual(result.path, path)
        self.assertEqual(result.mime_type, "text/markdown")
        self.assertEqual(result.size, 42)
        self.assertEqual(result.created, "2024-06-01T12:00:00+00:00")
        self.assertEqual(result.modified, "2024-07-01T08:00:00+00:00")

    def test_all_subclasses_are_vault_file_instances(self) -> None:
        cases = [
            ("note.md", "text/markdown"),
            ("board.canvas", "application/octet-stream"),
            ("doc.pdf", "application/pdf"),
            ("photo.png", "image/png"),
            ("track.mp3", "audio/mpeg"),
            ("clip.mp4", "video/mp4"),
            ("data.csv", "text/csv"),
            ("readme.txt", "text/plain"),
        ]
        for filename, mime in cases:
            with self.subTest(filename=filename):
                self.assertIsInstance(_classify(filename, mime), VaultFile)


class TestVaultFileProperties(unittest.TestCase):
    """file_name and mime_type computed properties."""

    def _make(self, filename: str, mime: str) -> VaultFile:
        return VaultFile(
            path=Path(filename),
            mime_type=mime,
            size=0,
            created="2024-01-01T00:00:00+00:00",
            modified="2024-01-01T00:00:00+00:00",
        )

    def test_file_name_returns_basename(self) -> None:
        vf = self._make("some/nested/note.md", "text/markdown")
        self.assertEqual(vf.file_name, "note.md")

    def test_file_name_includes_extension(self) -> None:
        vf = self._make("photo.png", "image/png")
        self.assertEqual(vf.file_name, "photo.png")

    def test_file_name_preserves_case(self) -> None:
        vf = self._make("Screenshot 2026-02-12 at 12.41.26.png", "image/png")
        self.assertEqual(vf.file_name, "Screenshot 2026-02-12 at 12.41.26.png")

    def test_mime_type_returns_correct_value(self) -> None:
        vf = self._make("doc.pdf", "application/pdf")
        self.assertEqual(vf.mime_type, "application/pdf")

    def test_properties_available_on_subclasses(self) -> None:
        cases = [
            ("note.md", "text/markdown"),
            ("doc.pdf", "application/pdf"),
            ("photo.png", "image/png"),
            ("track.mp3", "audio/mpeg"),
            ("clip.mp4", "video/mp4"),
            ("data.csv", "text/csv"),
            ("readme.txt", "text/plain"),
        ]
        for filename, mime in cases:
            with self.subTest(filename=filename):
                vf = _classify(filename, mime)
                self.assertEqual(vf.file_name, Path(filename).name)
                self.assertEqual(vf.mime_type, mime)


if __name__ == "__main__":
    unittest.main()
