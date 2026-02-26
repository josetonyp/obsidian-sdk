from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Vault

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestVaultParseFile(unittest.TestCase):
    """Vault.parse_file() dispatches to the correct parser."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_parse_markdown_returns_body_text(self) -> None:
        text = self.vault.parse_file("root.md")
        self.assertIsInstance(text, str)
        self.assertIn("Root Note", text)

    def test_parse_markdown_excludes_frontmatter(self) -> None:
        text = self.vault.parse_file("root.md")
        self.assertNotIn("knowledge-base", text)

    def test_parse_unsupported_type_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.vault.parse_file("level1/level2/level3/asset.txt")


if __name__ == "__main__":
    unittest.main()
