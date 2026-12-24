# check_markdown_links Module

**Path:** `scripts/ci/check_markdown_links.py`

## Description

Fail when a Markdown link points to a repository file or section that does not exist.

Checks relative and same-page links only (external URLs and mail links are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
Section anchors follow the headings and HTML anchors as GitHub renders them.
A commit range also reads the unchanged documents under ``docs/`` and
``agent-skills/``, so a renamed heading is found through the links that still
name it. Section links already broken at the merge base are listed but do not
fail the run; explicit paths have no base and report every broken section.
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
| `collections` | `Counter`, `deque` |
| `html` | `html` |
| `os` | `os` |
| `pathlib` | `Path` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `typing` | `Callable`, `NamedTuple` |
| `unicodedata` | `unicodedata` |
| `urllib.parse` | `unquote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Section](../entities/Section.md) | Class | 79 | `NamedTuple` | A link whose section cannot be found. |
| [Document](../entities/Document.md) | Class | 99 | `NamedTuple` | — |
| [Locate](../entities/Locate.md) | Type alias | 345 | `Callable[[str, str], 'tuple[str, Callable[[], str]] \| None']` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_punctuation` | `(character: str) -> bool` | — | — |
| `_strip_emphasis` | `(text: str) -> str` | — | Drop ``*`` and ``_`` runs that form emphasis, keeping those that stay literal. |
| `_heading_text` | `(source: str, references: set[str]) -> str` | — | The text GitHub renders for a heading written in Markdown or inline HTML. |
| `_slug` | `(text: str) -> str` | — | — |
| `_starts_block` | `(line: str) -> bool` | — | — |
| `_blocks` | `(lines: list[str]) -> tuple[list[tuple[int, str]], list[str], set[int]]` | — | Split Markdown into headings, the lines outside code and the numbers of raw HTML lines. |
| `_mask` | `(text: str) -> str` | — | Blank code spans and HTML comments while keeping every line in place. |
| `parse_markdown` | `(content: str) -> Document` | — | Read the links of a document and the anchors GitHub gives it. |
| `_section_links` | `(content: str) -> list[tuple[int, str, str, str]]` | — | Line, destination, path and decoded section of every local link that names a section. |
| `broken_sections` | `(paths: list[str], read: Callable[[str], str], locate: Locate) -> list[Section]` | — | Find the section links of ``paths`` that name no heading or anchor. |
| `_checkout_relative` | `(path: Path, fallback: Path) -> str` | — | Name a local file from the root of its checkout, however the caller spelled it. |
| `_checkout_root` | `(root: Path) -> Path` | — | — |
| `_local_sections` | `(root: Path, paths: list[str]) -> list[Section]` | — | — |
| `_tree_sections` | `(root: Path, commit: str, modes: dict[str, bytes], paths: list[str]) -> list[Section]` | — | — |
| `range_sections` | `(root: Path, changed: list[str], base: str, head: str) -> tuple[list[Section], list[Section]]` | — | Broken sections at ``head``, split into those this range introduced and those ``base`` already had. |
| `_git` | `(root: Path, *args: str) -> bytes` | — | — |
| `_git_paths` | `(root: Path, *args: str) -> list[str]` | — | — |
| `_tree_modes` | `(root: Path, head: str) -> dict[str, bytes]` | — | — |
| `_resolve_tree_path` | `(root: Path, head: str, modes: dict[str, bytes], path: str) -> str \| None` | — | — |
| `broken_links` | `(root: Path, paths: list[str], head: str \| None = None) -> list[str]` | — | — |
| `_git_revision` | `(root: Path, *args: str, quiet: bool = False) -> str \| None` | — | — |
| `_commit` | `(root: Path, ref: str) -> str \| None` | — | — |
| `parse_args` | `(argv: list[str]) -> argparse.Namespace` | — | — |
| `main` | `(argv: list[str]) -> int` | — | — |
