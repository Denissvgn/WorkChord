# test_check_markdown_links Module

**Path:** `scripts/ci/tests/test_check_markdown_links.py`

## Description

The documentation job fails on relative links that point nowhere, down to the section.

## Imports

| Source | Symbols |
|--------|---------|
| `check_markdown_links` | `links` |
| `contextlib` | `contextlib` |
| `io` | `io` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest`, `mock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [BrokenLinks](../entities/BrokenLinks.md) | 16 | `unittest.TestCase` | — |
| [SectionLinks](../entities/SectionLinks.md) | 116 | `unittest.TestCase` | — |
| [CommittedBranch](../entities/CommittedBranch.md) | 175 | `unittest.TestCase` | The link check diffs a committed branch against its base, from a real git repository. |
