from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Vault
from obsidian_sdk.types import VaultFile

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestVaultTags(unittest.TestCase):
    """Vault.tags() builds a tag → files index across all notes."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_returns_dict(self) -> None:
        self.assertIsInstance(self.vault.tags(), dict)

    def test_known_tag_present(self) -> None:
        tags = self.vault.tags()
        self.assertIn("testing", tags)

    def test_testing_tag_maps_to_multiple_files(self) -> None:
        tags = self.vault.tags()
        # note_l1 (inline) and note_l2 (frontmatter + inline) both have #testing
        self.assertGreaterEqual(len(tags["testing"]), 2)

    def test_tag_values_are_vault_file_lists(self) -> None:
        for files in self.vault.tags().values():
            for vf in files:
                self.assertIsInstance(vf, VaultFile)


if __name__ == "__main__":
    unittest.main()
