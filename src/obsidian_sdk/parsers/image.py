from __future__ import annotations

from pathlib import Path

from .base import FileParser

_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".gif", ".webp"}


class ImageParser(FileParser):
    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in _IMAGE_SUFFIXES

    def extract_text(self, path: Path) -> str:
        try:
            import pytesseract
            from PIL import Image
        except ImportError as e:
            raise ImportError(
                "Image parsing requires 'pytesseract' and 'Pillow'. "
                "Install with: pip install 'obsidian-sdk[image]'"
            ) from e
        return pytesseract.image_to_string(Image.open(path))
