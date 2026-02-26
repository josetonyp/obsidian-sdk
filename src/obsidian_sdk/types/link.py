"""Link type — a wikilink or markdown link found in a note."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass
class Link:
    text: str
    target: str
    link_type: Literal["wikilink", "markdown"]
    line: int
