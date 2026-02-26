from __future__ import annotations

import unittest
from pathlib import Path

from obsidian_sdk import Vault

FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "obsidian_vault"


class TestVaultOrphans(unittest.TestCase):
    """Vault.orphans() returns files with no incoming links."""

    def setUp(self) -> None:
        self.vault = Vault(FIXTURES)

    def test_returns_list(self) -> None:
        self.assertIsInstance(self.vault.orphans(), list)

    def test_asset_txt_is_orphan(self) -> None:
        orphan_names = {vf.path.name for vf in self.vault.orphans()}
        self.assertIn("asset.txt", orphan_names)

    def test_linked_notes_are_not_orphans(self) -> None:
        # note_l1 is linked from root.md via [[note_l1]]
        orphan_names = {vf.path.name for vf in self.vault.orphans()}
        self.assertNotIn("note_l1.md", orphan_names)


if __name__ == "__main__":
    unittest.main()
