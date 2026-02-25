# Obsidian SDK (Python)

Python SDK for working with Obsidian vaults on disk

## Install

```bash
pip install obsidian-sdk
```

Optional extras:

```bash
pip install "obsidian-sdk[all]"
```

## Usage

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

## Obsidian (Local SDK, CLI-Style Behavior)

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
pytest
```
