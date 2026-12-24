# check_markdown_links Module

**Path:** `scripts/ci/check_markdown_links.py`

## Description

Fail when a changed Markdown document links to a repository file that does not exist.

Checks relative links only (external URLs, mail links and same-page anchors are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
Generated wiki pages under ``docs/llm_wiki/`` are left to the wiki tooling.
Use ``--base`` and ``--head`` (refs or commits, diffed from their merge base) to check
a committed branch locally. Without a base input, use the merge base of
``origin/main`` and the requested head. Diff mode reads the requested head's
tree. Positional paths check local files relative to the caller and resolve
root-relative links from the checkout root when available. Unknown options,
unresolvable refs and missing paths exit non-zero.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `collections` | `deque` |
| `os` | `os` |
| `pathlib` | `Path` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_git` | `(root: Path, *args: str) -> bytes` | — | — |
| `_git_paths` | `(root: Path, *args: str) -> list[str]` | — | — |
| `_tree_modes` | `(root: Path, head: str) -> dict[str, bytes]` | — | — |
| `_resolve_tree_path` | `(root: Path, head: str, modes: dict[str, bytes], path: str) -> str \| None` | — | — |
| `broken_links` | `(root: Path, paths: list[str], head: str \| None = None) -> list[str]` | — | — |
| `_git_revision` | `(root: Path, *args: str, quiet: bool = False) -> str \| None` | — | — |
| `_commit` | `(root: Path, ref: str) -> str \| None` | — | — |
| `parse_args` | `(argv: list[str]) -> argparse.Namespace` | — | — |
| `main` | `(argv: list[str]) -> int` | — | — |
