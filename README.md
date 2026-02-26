# Obsidian SDK (Python)

Python SDK for working with Obsidian vaults on disk — version **0.2.0**

## Install

```bash
pip install obsidian-sdk
```

Optional extras:

```bash
pip install "obsidian-sdk[image]"   # OCR via pytesseract + Pillow
pip install "obsidian-sdk[pdf]"     # PDF text extraction via pdfplumber
pip install "obsidian-sdk[docs]"    # .docx parsing via python-docx
pip install "obsidian-sdk[all]"     # all of the above
```

## Quick start

```python
from obsidian_sdk import Vault

vault = Vault("/path/to/vault")
notes = vault.notes()
first = notes[0]

print(first.header)
print(first.tags)
print(first.links)
print(first.word_count)
```

## Typed file hierarchy

`Vault.scan()` returns typed subclasses of `VaultFile`. Use `isinstance` to branch on file kind:

```python
from obsidian_sdk import Note, Vault
from obsidian_sdk.types import Audio, Canvas, Document, Image, PDF, Spreadsheet, Video

for f in Vault("~/my-vault").scan():
    match f:
        case Note():        ...  # .md — full parser available
        case Canvas():      ...  # .canvas
        case PDF():         ...  # .pdf
        case Image():       ...  # png, jpg, gif, svg, webp, avif, …
        case Audio():       ...  # mp3, wav, ogg, m4a, …
        case Video():       ...  # mp4, mkv, mov, avi, …
        case Spreadsheet(): ...  # xlsx, csv, ods, xls
        case Document():    ...  # docx, txt, rtf, odt
        case _:             ...  # unrecognised — plain VaultFile
```

Every `VaultFile` instance carries:

| Property | Description |
| --- | --- |
| `path` | Absolute `Path` to the file |
| `file_name` | Basename with extension — `"note.md"` |
| `mime_type` | MIME type string — `"text/markdown"` |
| `size` | File size in bytes |
| `created` | ISO 8601 UTC creation timestamp |
| `modified` | ISO 8601 UTC last-modified timestamp |

## Note

`Note` inherits from `VaultFile`, so it carries all the fields above plus the full markdown parser API:

```python
from obsidian_sdk import Note

note = Note("vault/daily.md")

# VaultFile fields
print(note.size, note.mime_type, note.created)

# Parser properties (lazy, read from disk on access)
print(note.header)       # str | None — first H1 heading
print(note.frontmatter)  # dict
print(note.tags)         # list[Tag]
print(note.links)        # list[Link]
print(note.word_count)   # int
print(note.body)         # plain text content

# Write operations (atomic)
note.update_frontmatter({"status": "done"})
note.update_header("New Title")
```

## Obsidian (CLI-style filesystem operations)

The `Obsidian` class ports CLI-style behaviors into **direct filesystem operations**. It does not invoke
the Obsidian app or any external CLI, making it safe for batch and programmatic editing.

```python
from obsidian_sdk import Obsidian

obsidian = Obsidian("/path/to/vault")
obsidian.create("inbox.md", "Hello")
obsidian.append("inbox.md", "\nMore text")
matches = obsidian.search("Hello")
print(len(matches))
```

Supported operations:
- read, create, overwrite, append, prepend
- list, search
- tags, links
- properties, property_set, property_remove, aliases
- word_count, character_count
- rename, move, delete
- daily

## Testing

```bash
source .venv/bin/activate
pip install -e .
python -m pytest tests
```
