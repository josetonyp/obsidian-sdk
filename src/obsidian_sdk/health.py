from __future__ import annotations

from pathlib import Path

from .types.note import Note
from .types import VaultFile


def find_orphans(vault_files: list[VaultFile], notes: list[Note]) -> list[VaultFile]:
    """Return files that are not referenced by any wikilink or markdown link."""
    referenced: set[str] = set()
    for note in notes:
        for link in note.links:
            # Normalise target: strip extension if present, lowercase
            target = link.target.strip()
            referenced.add(target.lower())
            referenced.add(Path(target).stem.lower())

    orphans: list[VaultFile] = []
    for vf in vault_files:
        stem = vf.path.stem.lower()
        name = vf.path.name.lower()
        if stem not in referenced and name not in referenced:
            orphans.append(vf)
    return orphans
