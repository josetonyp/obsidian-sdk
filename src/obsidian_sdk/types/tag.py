"""Tag type — an Obsidian tag with its source location."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass
class Tag:
    name: str
    source: Literal["inline", "frontmatter"]
