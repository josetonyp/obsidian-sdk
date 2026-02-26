from __future__ import annotations

from dataclasses import dataclass
from datetime import date as date_cls
from pathlib import Path
import re

import frontmatter

from .types.note import Note
from .vault import Vault
from .types import Link, Tag


@dataclass(frozen=True)
class SearchMatch:
    path: Path
    line: int
    text: str


@dataclass(frozen=True)
class LinkRef:
    path: Path
    link: Link


class Obsidian:
    """Local, filesystem-first SDK for Obsidian vault operations.

    This class ports CLI-style behaviors into direct file operations so callers can
    manipulate notes in bulk without invoking the Obsidian app or any external CLI.
    """

    def __init__(self, root: str | Path) -> None:
        self.vault = Vault(root)

    # --- Path resolution -------------------------------------------------

    def resolve_path(self, target: str | Path, allow_missing: bool = False) -> Path:
        p = Path(target)
        if p.is_absolute():
            if p.exists() or allow_missing:
                return p
            raise FileNotFoundError(p)

        candidate = self.vault.root / p
        if candidate.exists() or allow_missing:
            return candidate

        name = p.name
        stem = Path(name).stem.lower()
        matches = [vf.path for vf in self.vault.scan() if vf.path.stem.lower() == stem]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise ValueError(f"Multiple matches for {target!r}: {matches}")

        if allow_missing:
            if p.suffix:
                return self.vault.root / p
            return self.vault.root / f"{p}.md"
        raise FileNotFoundError(p)

    # --- Read/write ------------------------------------------------------

    def read(self, file: str | Path) -> str:
        path = self.resolve_path(file)
        return path.read_text(encoding="utf-8")

    def create(self, file: str | Path, content: str = "", overwrite: bool = False) -> Path:
        path = self.resolve_path(file, allow_missing=True)
        if path.exists() and not overwrite:
            raise FileExistsError(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def overwrite(self, file: str | Path, content: str = "") -> Path:
        return self.create(file, content=content, overwrite=True)

    def append(self, file: str | Path, content: str) -> Path:
        path = self.resolve_path(file, allow_missing=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(existing + content, encoding="utf-8")
        return path

    def prepend(self, file: str | Path, content: str) -> Path:
        path = self.resolve_path(file, allow_missing=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(content + existing, encoding="utf-8")
        return path

    # --- Discovery -------------------------------------------------------

    def list(self, path: str | Path | None = None, recursive: bool = True) -> list[Path]:
        base = self.resolve_path(path, allow_missing=True) if path else self.vault.root
        if not base.exists():
            raise FileNotFoundError(base)
        if base.is_file():
            return [base]

        if recursive:
            paths = [p for p in base.rglob("*") if p.is_file()]
        else:
            paths = [p for p in base.iterdir() if p.is_file()]
        return sorted(paths)

    def search(
        self,
        query: str,
        path: str | Path | None = None,
        regex: bool = False,
        case_sensitive: bool = False,
    ) -> list[SearchMatch]:
        files = self.list(path, recursive=True)
        matches: list[SearchMatch] = []
        if regex:
            flags = 0 if case_sensitive else re.IGNORECASE
            pattern = re.compile(query, flags=flags)
        else:
            pattern = None
            query_cmp = query if case_sensitive else query.lower()

        for p in files:
            try:
                content = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for i, line in enumerate(content.splitlines(), start=1):
                if pattern:
                    if pattern.search(line):
                        matches.append(SearchMatch(path=p, line=i, text=line))
                else:
                    hay = line if case_sensitive else line.lower()
                    if query_cmp in hay:
                        matches.append(SearchMatch(path=p, line=i, text=line))
        return matches

    def tags(self) -> dict[str, list[Tag]]:
        index: dict[str, list[Tag]] = {}
        for note in self.vault.notes():
            for tag in note.tags:
                index.setdefault(tag.name, []).append(tag)
        return index

    def links(self) -> list[LinkRef]:
        refs: list[LinkRef] = []
        for note in self.vault.notes():
            for link in note.links:
                refs.append(LinkRef(path=note.path, link=link))
        return refs

    # --- Frontmatter / properties ---------------------------------------

    def properties(self, file: str | Path | None = None) -> dict:
        if file is not None:
            path = self.resolve_path(file)
            post = frontmatter.load(str(path))
            return dict(post.metadata)
        return {note.path: note.frontmatter for note in self.vault.notes()}

    def property_set(self, file: str | Path, key: str, value: object) -> None:
        path = self.resolve_path(file)
        post = frontmatter.load(str(path))
        post.metadata[key] = value
        path.write_text(frontmatter.dumps(post), encoding="utf-8")

    def property_remove(self, file: str | Path, key: str) -> None:
        path = self.resolve_path(file)
        post = frontmatter.load(str(path))
        if key in post.metadata:
            post.metadata.pop(key)
            path.write_text(frontmatter.dumps(post), encoding="utf-8")

    def aliases(self, file: str | Path) -> list[str]:
        props = self.properties(file)
        raw = props.get("aliases", props.get("alias", []))
        if isinstance(raw, str):
            return [raw]
        if isinstance(raw, list):
            return [str(v) for v in raw]
        return []

    # --- Counts ----------------------------------------------------------

    def word_count(self, file: str | Path) -> int:
        note = Note(self.resolve_path(file))
        return note.word_count

    def character_count(self, file: str | Path) -> int:
        note = Note(self.resolve_path(file))
        return len(note.body)

    # --- File operations -------------------------------------------------

    def rename(self, file: str | Path, new_name: str | Path) -> Path:
        src = self.resolve_path(file)
        new_path = Path(new_name)
        if new_path.is_absolute() or new_path.parent != Path("."):
            dst = self.resolve_path(new_path, allow_missing=True)
        else:
            dst = src.with_name(str(new_name))
        dst.parent.mkdir(parents=True, exist_ok=True)
        return src.rename(dst)

    def move(self, file: str | Path, folder: str | Path) -> Path:
        src = self.resolve_path(file)
        dest_dir = self.resolve_path(folder, allow_missing=True)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dst = dest_dir / src.name
        return src.rename(dst)

    def delete(self, file: str | Path) -> None:
        path = self.resolve_path(file)
        path.unlink()

    # --- Daily notes -----------------------------------------------------

    def daily(
        self,
        day: date_cls | str | None = None,
        folder: str | Path | None = None,
        template: str | Path | None = None,
    ) -> Path:
        if day is None:
            day = date_cls.today()
        if isinstance(day, str):
            day_str = day
        else:
            day_str = day.isoformat()

        filename = f"{day_str}.md"
        base = self.resolve_path(folder, allow_missing=True) if folder else self.vault.root
        base.mkdir(parents=True, exist_ok=True)
        path = base / filename

        if not path.exists():
            content = ""
            if template:
                template_path = self.resolve_path(template)
                content = template_path.read_text(encoding="utf-8")
            path.write_text(content, encoding="utf-8")
        return path

