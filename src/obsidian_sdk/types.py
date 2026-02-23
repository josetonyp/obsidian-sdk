from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal


@dataclass
class VaultFile:
    path: Path
    file_type: str
    size: int
    created: str   # ISO 8601 UTC
    modified: str  # ISO 8601 UTC


@dataclass
class Tag:
    name: str
    source: Literal["inline", "frontmatter"]


@dataclass
class Link:
    text: str
    target: str
    link_type: Literal["wikilink", "markdown"]
    line: int
