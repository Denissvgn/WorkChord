# test_lane_guide Module

**Path:** `scripts/ci/tests/test_lane_guide.py`

## Description

The shell blocks of the guide to several lanes on one machine remove only the lane that the shell set up.

The blocks are read from the documents and run in temporary repositories by bash, and by zsh where it is installed.
``rm`` and ``npm`` are replaced by functions that print, and ``docker`` by one that keeps no containers.

## Imports

| Source | Symbols |
|--------|---------|
| `contextlib` | `contextmanager` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `textwrap` | `textwrap` |
| `unittest` | `unittest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Machine](../entities/test_lane_guide_Machine.md) | 53 | — | A primary checkout with an origin, in a folder whose path has a space. |
| [LaneGuideTests](../entities/LaneGuideTests.md) | 130 | `unittest.TestCase` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `blocks` | `(document: str, heading: str) -> list[str]` | — | The bash blocks of the section under ``heading``. |
| `block` | `(document: str, heading: str, containing: str) -> str` | — | — |
| `clean_up` | `() -> str` | — | — |
| `use` | `(record: Path) -> str` | — | — |
| `fresh_machine` | `(shell: str)` | `@contextmanager` | — |
