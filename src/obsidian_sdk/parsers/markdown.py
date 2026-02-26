from __future__ import annotations

import re
from pathlib import Path

import frontmatter

from ..types.link import Link
from ..types.tag import Tag
from .base import FileParser

_INLINE_TAG_RE = re.compile(r"(?<!\S)#([A-Za-z_/][A-Za-z0-9_/\-]*)")
_WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
_MDLINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")


class MarkdownParser(FileParser):
    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in {".md", ".markdown"}

    def extract_text(self, path: Path) -> str:
        post = frontmatter.load(str(path))
        return post.content

    # --- Frontmatter ----------------------------------------------------------

    def load_frontmatter(self, path: Path) -> dict:
        post = frontmatter.load(str(path))
        return dict(post.metadata)

    def save_frontmatter(self, path: Path, data: dict, merge: bool = True) -> None:
        post = frontmatter.load(str(path))
        if merge:
            post.metadata.update(data)
        else:
            post.metadata = data
        path.write_text(frontmatter.dumps(post), encoding="utf-8")

    # --- Tags -----------------------------------------------------------------

    def extract_tags(self, path: Path) -> list[Tag]:
        post = frontmatter.load(str(path))
        tags: list[Tag] = []

        raw_fm = post.metadata.get("tags", [])
        if isinstance(raw_fm, str):
            raw_fm = [raw_fm]
        for t in raw_fm:
            tags.append(Tag(name=str(t).lstrip("#"), source="frontmatter"))

        for match in _INLINE_TAG_RE.finditer(post.content):
            tags.append(Tag(name=match.group(1), source="inline"))

        return tags

    # --- Links ----------------------------------------------------------------

    def extract_links(self, path: Path) -> list[Link]:
        post = frontmatter.load(str(path))
        links: list[Link] = []
        for i, line in enumerate(post.content.splitlines(), start=1):
            for m in _WIKILINK_RE.finditer(line):
                links.append(Link(text=m.group(1), target=m.group(1), link_type="wikilink", line=i))
            for m in _MDLINK_RE.finditer(line):
                links.append(Link(text=m.group(1), target=m.group(2), link_type="markdown", line=i))
        return links

    # --- Header ---------------------------------------------------------------

    def get_header(self, path: Path) -> str | None:
        post = frontmatter.load(str(path))
        for line in post.content.splitlines():
            stripped = line.strip()
            if stripped.startswith("# "):
                return stripped[2:].strip()
        return None

    def set_header(self, path: Path, title: str) -> None:
        post = frontmatter.load(str(path))
        lines = post.content.splitlines()
        new_h1 = f"# {title}"
        if lines and lines[0].strip().startswith("# "):
            lines[0] = new_h1
        else:
            lines.insert(0, new_h1)
        post.content = "\n".join(lines)
        path.write_text(frontmatter.dumps(post), encoding="utf-8")

    # --- Word count -----------------------------------------------------------

    def word_count(self, path: Path) -> int:
        post = frontmatter.load(str(path))
        return len(post.content.split())
