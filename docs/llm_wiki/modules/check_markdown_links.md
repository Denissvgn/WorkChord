# check_markdown_links Module

**Path:** `scripts/ci/check_markdown_links.py`

## Description

Fail when a changed Markdown document links to a repository file that does not exist.

Checks relative links only (external URLs, mail links and same-page anchors are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
Generated wiki pages under ``docs/llm_wiki/`` are left to the wiki tooling.
Use ``--base`` and ``--head`` (refs or commits, diffed from their merge base) to check
a committed branch locally; positional paths check exactly those files. Unknown
options, unresolvable refs and missing paths exit non-zero.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `classify_change_scope` | `changed_paths` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `broken_links` | `(root: Path, relative_paths: list[str]) -> list[str]` | — | — |
| `_commit_exists` | `(ref: str, root: Path) -> bool` | — | — |
| `parse_args` | `(argv: list[str]) -> argparse.Namespace` | — | — |
| `main` | `(argv: list[str]) -> int` | — | — |
