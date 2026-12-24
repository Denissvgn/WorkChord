#!/usr/bin/env python3
"""Fail when a Markdown link points to a repository file or section that does not exist.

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
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import html
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from typing import Callable, NamedTuple
import unicodedata
from urllib.parse import unquote

LINK_PATTERN = re.compile(r'!?\[[^\]]*\]\((<[^<>\n]*>|[^)\s]+)(?:\s+"[^"]*")?\)')
SKIPPED_PREFIXES = ("http://", "https://", "mailto:", "#", "tel:")
WIKI_PREFIX = "docs/llm_wiki/"
# Documents whose section links are checked even when a commit range leaves them unchanged.
SECTION_SOURCE_PREFIXES = ("docs/", "agent-skills/")
MARKDOWN_SUFFIXES = (".md", ".markdown")

# A link or image destination, so that both links of a linked image are seen.
DESTINATION_PATTERN = re.compile(r"""\]\([ \t\n]*(<[^<>\n]*>|[^)\s]+)(?:[ \t\n]+(?:"[^"]*"|'[^']*'))?[ \t\n]*\)""")
FENCE_PATTERN = re.compile(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})")
ATX_PATTERN = re.compile(r" {0,3}#{1,6}(?:[ \t]+(.*))?$")
SETEXT_PATTERN = re.compile(r" {0,3}(?:=+|-+)[ \t]*$")
TABLE_DELIMITER = re.compile(r"(?=[^|]*\|)\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?$")
BREAK_PATTERN = re.compile(r" {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
QUOTE_PATTERN = re.compile(r" {0,3}> ?")
LIST_PATTERN = re.compile(r"( {0,3}(?:[-+*]|(\d{1,9})[.)]))(?=[ \t]|$)([ \t]*)")
# Each raw HTML opening with the text that closes it; None closes at a blank line.
HTML_BLOCKS = (
    (re.compile(r" {0,3}<(?:script|pre|style|textarea)(?=[\s>]|$)", re.I), r"</(?:script|pre|style|textarea)>"),
    (re.compile(r" {0,3}<!--"), r"-->"),
    (re.compile(r" {0,3}<\?"), r"\?>"),
    (re.compile(r" {0,3}<![A-Za-z]"), r">"),
    (re.compile(r" {0,3}<!\[CDATA\["), r"\]\]>"),
    (re.compile(r" {0,3}</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|"
                r"details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|"
                r"header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|"
                r"search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)(?=\s|/?>|$)", re.I), None),
)
HTML_TAG_LINE = re.compile(r""" {0,3}</?[A-Za-z][A-Za-z0-9-]*(?:\s+[^\s"'=<>`/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*\s*/?>[ \t]*$""")
HTML_HEADING = re.compile(r"<h([1-6])(?=[\s>])[^>]*>(.*?)</h\1\s*>", re.I | re.S)
HTML_ANCHOR = re.compile(r"""<[A-Za-z][A-Za-z0-9-]*(?:\s+[^\s"'=<>`/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*?"""
                         r"""\s+(?:id|name)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.I)
REFERENCE_DEFINITION = re.compile(r"^ {0,3}\[([^\]\n]+)\]:", re.M)
INLINE_LITERAL = re.compile(
    r"""\\([!-/:-@\[-`{-~])"""  # backslash escape
    r"""|(?<!`)(`+)(?!`)(.+?)(?<!`)\2(?!`)"""  # code span
    r"""|<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^<>\s]*|[^<>\s@]+@[^<>\s@]+)>"""  # autolink
    r"""|(<!--.*?-->|</?[A-Za-z][A-Za-z0-9-]*(?:\s+[^<>]*?)?/?>)""",  # raw HTML
    re.S)
LINK_DESTINATION = r"""\(\s*(?:<[^<>\n]*>|(?:[^()\s]|\((?:[^()\s]|\([^()\s]*\))*\))*)(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
# Alphabetic symbols that count as word characters without being letters.
ALPHABETIC_SYMBOLS = ((0x24B6, 0x24E9), (0x1F130, 0x1F149), (0x1F150, 0x1F169), (0x1F170, 0x1F189))


class Section(NamedTuple):
    """A link whose section cannot be found."""

    source: str
    line: int
    target: str
    destination: str
    fragment: str
    error: str = ""

    def key(self) -> tuple[str, str, str, bool]:
        # A document that could not be read at the base never excuses a section missing at the head.
        return self.source, self.destination, self.fragment, bool(self.error)

    def message(self) -> str:
        reason = (f"could not read {self.destination} to check the section: {self.error}" if self.error
                  else f'no heading or anchor "{self.fragment}" in {self.destination}')
        return f"{self.source}:{self.line}: section does not exist: {self.target} ({reason})"


class Document(NamedTuple):
    links: list[tuple[int, str]]  # line and destination of each Markdown link outside code
    anchors: set[str]


def _punctuation(character: str) -> bool:
    return character == "\0" or (not character.isspace() and unicodedata.category(character)[0] in "PS")


def _strip_emphasis(text: str) -> str:
    """Drop ``*`` and ``_`` runs that form emphasis, keeping those that stay literal."""
    removed: set[int] = set()
    openers: list[list] = []  # delimiter, first unused position, end, original length, can also close
    for match in re.finditer(r"\*+|_+", text):
        start, end = match.span()
        before = text[start - 1] if start else " "
        after = text[end] if end < len(text) else " "
        left = not after.isspace() and (not _punctuation(after) or before.isspace() or _punctuation(before))
        right = not before.isspace() and (not _punctuation(before) or after.isspace() or _punctuation(after))
        mark = text[start]
        if mark == "_":
            can_open = left and (not right or _punctuation(before))
            can_close = right and (not left or _punctuation(after))
        else:
            can_open, can_close = left, right
        length = end - start
        while can_close and start < end:
            for index in range(len(openers) - 1, -1, -1):
                other, first, last, original, also_closes = openers[index]
                odd = (also_closes or can_open) and (original + length) % 3 == 0 and length % 3 != 0
                if other == mark and not odd:
                    break
            else:
                break
            used = 2 if last - first >= 2 and end - start >= 2 else 1
            removed.update(range(last - used, last))
            removed.update(range(start, start + used))
            start += used
            del openers[index + 1:]
            openers[index][2] -= used
            if openers[index][2] == first:
                del openers[index]
        if can_open and start < end:
            openers.append([mark, start, end, length, can_close])
    return "".join(character for index, character in enumerate(text) if index not in removed)


def _heading_text(source: str, references: set[str]) -> str:
    """The text GitHub renders for a heading written in Markdown or inline HTML."""
    literals: list[str] = []

    def literal(match: re.Match) -> str:
        escaped, _, code, autolink, markup = match.groups()
        if markup is not None:
            return ""
        if code is not None and code.startswith(" ") and code.endswith(" ") and code.strip(" "):
            code = code[1:-1]
        literals.append(next(value for value in (escaped, code, autolink) if value is not None))
        return f"\0{len(literals) - 1}\0"

    def reference(match: re.Match) -> str:
        label = match.group(1)
        return "]" if not label or label.casefold() in references else match.group(0)

    text = INLINE_LITERAL.sub(literal, source.replace("\0", ""))
    text = re.sub(r"!\[(?:[^\[\]]|\[[^\[\]]*\])*\](?:" + LINK_DESTINATION + r"|\[[^\[\]]*\])", "", text)
    text = re.sub(r"\]" + LINK_DESTINATION, "]", text)
    text = re.sub(r"\]\[([^\[\]]*)\]", reference, text)
    text = html.unescape(_strip_emphasis(text))
    return re.sub("\0(\\d+)\0", lambda match: literals[int(match.group(1))], text)


def _slug(text: str) -> str:
    kept = []
    for character in text:
        if character == " ":
            kept.append("-")
            continue
        # One character at a time: GitHub lowercases without contextual forms such as the final sigma.
        for lower in character.lower():
            category = unicodedata.category(lower)
            if (lower in "-\u200c\u200d" or category[0] in "LM" or category in ("Nd", "Nl", "Pc")
                    or any(first <= ord(lower) <= last for first, last in ALPHABETIC_SYMBOLS)):
                kept.append(lower)
    return "".join(kept)


def _starts_block(line: str) -> bool:
    item = LIST_PATTERN.match(line)
    return bool(FENCE_PATTERN.match(line) or ATX_PATTERN.match(line) or QUOTE_PATTERN.match(line)
                or BREAK_PATTERN.match(line) or (item and line[item.end():] and item.group(2) in (None, "1"))
                or any(pattern.match(line) for pattern, _ in HTML_BLOCKS))


def _blocks(lines: list[str]) -> tuple[list[tuple[int, str]], list[str], set[int]]:
    """Split Markdown into headings, the lines outside code and the numbers of raw HTML lines."""
    headings: list[tuple[int, str]] = []
    visible = [""] * len(lines)
    raw_html: set[int] = set()
    containers: list[int] = []  # list item content widths; 0 stands for a block quote
    paragraph: list[str] = []
    fence = closing = ""
    in_html = False
    start = 0
    if lines and lines[0].rstrip() == "---":  # front matter renders as a table
        start = next((i + 1 for i in range(1, len(lines)) if lines[i].rstrip() in ("---", "...")), 0)
    for index in range(start, len(lines)):
        indent = re.match(r"[ \t]*", lines[index]).group()
        line = indent.expandtabs(4) + lines[index][len(indent):]
        matched = 0
        for width in containers:
            if not width:
                quote = QUOTE_PATTERN.match(line)
                if not quote:
                    break
                line = line[quote.end():]
            elif len(line) - len(line.lstrip(" ")) >= width:
                line = line[width:]
            elif line.strip():
                break
            matched += 1
        if matched < len(containers):
            if paragraph and line.strip() and not _starts_block(line):  # lazy continuation
                paragraph.append(line.strip(" \t"))
                visible[index] = line
                continue
            del containers[matched:]
            paragraph, fence, in_html = [], "", False
        if fence:
            if re.match(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*$", line):
                fence = ""
            continue
        if in_html:
            if not line.strip() and not closing:
                in_html = False
                continue
            visible[index] = line
            raw_html.add(index)
            in_html = not (closing and re.search(closing, line, re.I))
            continue
        if not line.strip():
            paragraph = []
            continue
        # A table is not a paragraph, so a line under its rows is not a heading underline.
        if paragraph and SETEXT_PATTERN.match(line) and not any(map(TABLE_DELIMITER.match, paragraph[1:])):
            headings.append((index - len(paragraph), "\n".join(paragraph)))
            paragraph = []
            continue
        while not BREAK_PATTERN.match(line):
            quote = QUOTE_PATTERN.match(line)
            item = LIST_PATTERN.match(line)
            if quote:
                containers.append(0)
                line = line[quote.end():]
            elif item and not (paragraph and (not line[item.end():] or item.group(2) not in (None, "1"))):
                spaces = len(item.group(3))
                if not line[item.end():] or spaces > 4:
                    spaces = 1
                containers.append(len(item.group(1)) + spaces)
                line = line[len(item.group(1)) + spaces:]
            else:
                break
            paragraph = []
        if not line.strip() or (not paragraph and line.startswith("    ")):
            continue
        opening = FENCE_PATTERN.match(line)
        if opening:
            fence, paragraph = opening.group(1), []
            continue
        visible[index] = line
        heading = ATX_PATTERN.match(line)
        if heading:
            content = (heading.group(1) or "").rstrip(" \t")
            headings.append((index, re.sub(r"(?:^|[ \t]+)#+$", "", content).strip(" \t")))
            paragraph = []
            continue
        if BREAK_PATTERN.match(line):
            paragraph = []
            continue
        block = next(((True, end) for pattern, end in HTML_BLOCKS if pattern.match(line)), None)
        if block is None and not paragraph and HTML_TAG_LINE.match(line):
            block = (True, None)
        if block:
            closing = block[1] or ""
            in_html = not (closing and re.search(closing, line, re.I))
            raw_html.add(index)
            paragraph = []
            continue
        paragraph.append(line.strip(" \t"))
    return headings, visible, raw_html


def _mask(text: str) -> str:
    """Blank code spans and HTML comments while keeping every line in place."""
    def blank(match: re.Match) -> str:
        if match.group(1) is not None:
            return match.group(0)
        return re.sub(r"[^\n]", " ", match.group(0))

    return re.sub(r"(\\.)|(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\2(?!`)|<!--.*?(?:-->|\Z)", blank, text, flags=re.S)


def parse_markdown(content: str) -> Document:
    """Read the links of a document and the anchors GitHub gives it."""
    lines = content.removeprefix("\ufeff").replace("\r\n", "\n").split("\n")
    headings, visible, raw_html = _blocks(lines)
    markup = _mask("\n".join(visible))
    prose = "\n".join("" if index in raw_html else line for index, line in enumerate(markup.split("\n")))
    references = {label.casefold() for label in REFERENCE_DEFINITION.findall(markup)}
    for match in HTML_HEADING.finditer(markup):
        first = markup.count("\n", 0, match.start())
        last = first + match.group(0).count("\n")
        # Masking blanks code spans, so the heading's own words come from the unmasked lines.
        inner = HTML_HEADING.search("\n".join(visible[first:last + 1]))
        headings.append((first, inner.group(2) if inner else match.group(2)))
    anchors: set[str] = set()
    seen: dict[str, int] = {}
    for _, text in sorted(headings, key=lambda heading: heading[0]):
        slug = result = _slug(_heading_text(text, references))
        while result in seen:
            seen[slug] += 1
            result = f"{slug}-{seen[slug]}"
        seen[result] = 0
        anchors.add(result)
    for match in HTML_ANCHOR.finditer(markup):
        anchors.add(html.unescape(next(value for value in match.groups() if value is not None)))
    links = [(prose.count("\n", 0, match.start(1)) + 1, match.group(1))
             for match in DESTINATION_PATTERN.finditer(prose)]
    return Document(links, anchors)


def _section_links(content: str) -> list[tuple[int, str, str, str]]:
    """Line, destination, path and decoded section of every local link that names a section."""
    found = []
    for line, target in parse_markdown(content).links:
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        if "#" not in target or "://" in target or target.startswith(tuple(p for p in SKIPPED_PREFIXES if p != "#")):
            continue
        path_part, fragment = target.split("#", 1)
        fragment = unquote(fragment)
        if fragment and fragment.lower() != "top":
            found.append((line, target, path_part, fragment))
    return found


Locate = Callable[[str, str], "tuple[str, Callable[[], str]] | None"]


def broken_sections(paths: list[str], read: Callable[[str], str], locate: Locate) -> list[Section]:
    """Find the section links of ``paths`` that name no heading or anchor.

    ``read`` returns a source document and ``locate`` returns the repository
    name and a reader for a Markdown destination, or None when there is no
    such file. Unreadable sources and missing files belong to the file check.
    A failure of git itself is raised, so that no document is skipped silently.
    """
    problems: list[Section] = []
    anchors: dict[str, set[str]] = {}
    for source in paths:
        try:
            content = read(source)
        except (OSError, UnicodeError):
            continue
        for line, target, path_part, fragment in _section_links(content):
            found = locate(source, path_part)
            if found is None:
                continue
            destination, load = found
            try:
                if destination not in anchors:
                    anchors[destination] = parse_markdown(load()).anchors
            except (OSError, UnicodeError) as exc:
                problems.append(Section(source, line, target, destination, fragment, str(exc)))
                continue
            if fragment not in anchors[destination] and fragment.removeprefix("user-content-") not in anchors[destination]:
                problems.append(Section(source, line, target, destination, fragment))
    return problems


def _checkout_relative(path: Path, fallback: Path) -> str:
    """Name a local file from the root of its checkout, however the caller spelled it."""
    parent = Path(os.path.realpath(path.parent))
    top = next((candidate for candidate in (parent, *parent.parents) if (candidate / ".git").exists()),
               Path(os.path.realpath(fallback)))
    return Path(os.path.relpath(parent / path.name, top)).as_posix()


def _checkout_root(root: Path) -> Path:
    checkout = _git_revision(root, "rev-parse", "--show-toplevel", quiet=True)
    return Path(checkout) if checkout else root


def _local_sections(root: Path, paths: list[str]) -> list[Section]:
    link_root: list[Path] = []

    def locate(source: str, path_part: str):
        document = root / source
        if not path_part:
            destination = document
        elif path_part.startswith("/"):
            if not link_root:
                link_root.append(_checkout_root(root))
            destination = link_root[0] / path_part.lstrip("/")
        else:
            destination = document.parent / path_part
        if not destination.is_file() or not destination.resolve().name.lower().endswith(MARKDOWN_SUFFIXES):
            return None
        destination = Path(os.path.normpath(destination))
        return _checkout_relative(destination, root), lambda: destination.read_text(encoding="utf-8")

    return broken_sections(paths, lambda source: (root / source).read_text(encoding="utf-8"), locate)


def _tree_sections(root: Path, commit: str, modes: dict[str, bytes], paths: list[str]) -> list[Section]:
    def content(name: str | None) -> str:
        if modes.get(name) not in (b"100644", b"100755"):
            raise FileNotFoundError("Path does not resolve in the requested tree.")
        return _git(root, "cat-file", "blob", f"{commit}:{name}").decode("utf-8")

    def locate(source: str, path_part: str):
        if not path_part:
            named = source
        elif path_part.startswith("/"):
            named = path_part.lstrip("/")
        else:
            named = posixpath.join(posixpath.dirname(source), path_part)
        resolved = _resolve_tree_path(root, commit, modes, named)
        if (modes.get(resolved) not in (b"100644", b"100755")
                or not resolved.lower().endswith(MARKDOWN_SUFFIXES)):
            return None
        return posixpath.normpath(named), lambda: content(resolved)

    return broken_sections(paths, lambda source: content(_resolve_tree_path(root, commit, modes, source)), locate)


def range_sections(root: Path, changed: list[str], base: str, head: str) -> tuple[list[Section], list[Section]]:
    """Broken sections at ``head``, split into those this range introduced and those ``base`` already had."""
    modes = _tree_modes(root, head)
    unchanged = sorted(name for name, mode in modes.items()
                       if name.startswith(SECTION_SOURCE_PREFIXES) and not name.startswith(WIKI_PREFIX)
                       and name.endswith(".md") and mode != b"040000" and name not in changed)
    problems = _tree_sections(root, head, modes, [*changed, *unchanged])
    if not problems:
        return [], []
    earlier = Counter(problem.key() for problem in _tree_sections(
        root, base, _tree_modes(root, base), sorted({problem.source for problem in problems})))
    introduced, existing = [], []
    for problem in problems:
        if earlier[problem.key()]:
            earlier[problem.key()] -= 1
            existing.append(problem)
        else:
            introduced.append(problem)
    return introduced, existing


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True, timeout=30).stdout


def _git_paths(root: Path, *args: str) -> list[str]:
    return [os.fsdecode(name) for name in _git(root, *args).split(b"\0") if name]


def _tree_modes(root: Path, head: str) -> dict[str, bytes]:
    modes = {}
    for entry in _git(root, "ls-tree", "-rtz", "--full-tree", head).split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            modes[os.fsdecode(name)] = metadata.split(b" ", 1)[0]
    return modes


def _resolve_tree_path(root: Path, head: str, modes: dict[str, bytes], path: str) -> str | None:
    pending = deque(path.split("/"))
    resolved: list[str] = []
    symlinks = 0
    while pending:
        part = pending.popleft()
        if part in ("", "."):
            continue
        if part == "..":
            if not resolved:
                return None
            resolved.pop()
            continue
        name = "/".join([*resolved, part])
        mode = modes.get(name)
        if mode == b"120000":
            symlinks += 1
            # Bound traversal through cycles as a filesystem lookup does.
            if symlinks > 40:
                return None
            target = os.fsdecode(_git(root, "cat-file", "blob", f"{head}:{name}"))
            if not target or target.startswith("/") or "\0" in target:
                return None
            pending.extendleft(reversed(target.split("/")))
        elif mode is None or (pending and mode not in (b"040000", b"160000")):
            return None
        else:
            resolved.append(part)
    return "/".join(resolved) or "."


def broken_links(root: Path, paths: list[str], head: str | None = None) -> list[str]:
    problems: list[str] = []
    modes = _tree_modes(root, head) if head is not None and paths else {}
    link_root = None
    for relative in paths:
        source = root / relative
        try:
            if head is None:
                content = source.read_text(encoding="utf-8")
            else:
                name = _resolve_tree_path(root, head, modes, relative)
                if name is None:
                    raise FileNotFoundError("Path does not resolve in the requested tree.")
                content = _git(root, "cat-file", "blob", f"{head}:{name}").decode("utf-8")
        except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
            location = f" at {head}" if head is not None else ""
            problems.append(f"{relative}: could not read Markdown{location}. Check that the file is available "
                            f"and UTF-8 encoded. {exc}")
            continue
        for target in LINK_PATTERN.findall(content):
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            if target.startswith(SKIPPED_PREFIXES) or "://" in target:
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            if head is None:
                if path_part.startswith("/"):
                    if link_root is None:
                        link_root = _checkout_root(root)
                    exists = (link_root / path_part.lstrip("/")).exists()
                else:
                    exists = (source.parent / path_part).exists()
            else:
                resolved = (path_part.lstrip("/") if path_part.startswith("/")
                            else posixpath.join(posixpath.dirname(relative), path_part))
                exists = _resolve_tree_path(root, head, modes, resolved) is not None
            if not exists:
                problems.append(f"{relative}: link target does not exist: {target}")
    return problems


def _git_revision(root: Path, *args: str, quiet: bool = False) -> str | None:
    try:
        return os.fsdecode(_git(root, *args).removesuffix(b"\n")) or None
    except subprocess.CalledProcessError:
        return None
    except (OSError, subprocess.SubprocessError) as exc:
        if not quiet:
            print(f"Could not run git {args[0]}: {exc}", file=sys.stderr)
        return None


def _commit(root: Path, ref: str) -> str | None:
    return _git_revision(root, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check relative and section links in the Markdown files changed between two commits.")
    parser.add_argument("--base", default=None,
                        help="base commit or ref; compare from its merge base with --head (default: BASE_SHA, else origin/main)")
    parser.add_argument("--head", default=None,
                        help="head commit or ref (default: HEAD_SHA, else HEAD)")
    parser.add_argument("paths", nargs="*", help="Markdown paths to check instead of a commit range")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    root = Path.cwd()
    head = None
    if args.paths:
        if args.base is not None or args.head is not None:
            print("Pass either paths or --base/--head, not both", file=sys.stderr)
            return 1
        missing = [p for p in args.paths if not (root / p).exists()]
        for path in missing:
            print(f"Path does not exist: {path}", file=sys.stderr)
        if missing:
            return 1
        paths = args.paths
    else:
        top_level = _git_revision(root, "rev-parse", "--show-toplevel")
        if not top_level:
            print("Cannot find the repository root. Run from a checkout or pass explicit paths.", file=sys.stderr)
            return 1
        root = Path(top_level)
        base_ref = args.base if args.base is not None else os.environ.get("BASE_SHA")
        head_ref = args.head if args.head is not None else (os.environ.get("HEAD_SHA") or "HEAD")
        head = _commit(root, head_ref)
        if not head:
            print(f"Cannot resolve head {head_ref!r} to a commit; fetch it first", file=sys.stderr)
            return 1
        if base_ref is None:
            upstream = _commit(root, "refs/remotes/origin/main")
            base = _git_revision(root, "merge-base", upstream, head) if upstream else None
            if not base:
                print(f"Cannot find a merge base for origin/main and {head_ref!r}. "
                      "Fetch origin/main and deepen shallow history if needed, or pass --base or explicit paths.",
                      file=sys.stderr)
                return 1
        else:
            base = _commit(root, base_ref) if base_ref else None
            if not base:
                print(f"Cannot resolve base {base_ref!r} to a commit; fetch it or pass a valid --base", file=sys.stderr)
                return 1
        try:
            paths = _git_paths(root, "diff", "--name-only", "--no-renames", "--diff-filter=d", "-z",
                               f"{base}...{head}", "--")
        except (OSError, subprocess.SubprocessError):
            print("Could not determine the changed files. Fetch the shared history or pass explicit paths.",
                  file=sys.stderr)
            return 1
    # Explicit paths are spelled from the caller, so name them from the checkout before excluding the wiki.
    checked = [p for p in paths if p.endswith(".md")
               and not (p if head else _checkout_relative(root / p, root)).startswith(WIKI_PREFIX)]
    existing: list[Section] = []
    try:
        problems = broken_links(root, checked, head)
        if head:
            merge_base = os.fsdecode(_git(root, "merge-base", base, head).strip())
            sections, existing = range_sections(root, checked, merge_base, head)
        else:
            sections = _local_sections(root, checked)
        problems += [section.message() for section in sections]
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Could not read the repository tree at {head}. Check that the requested revision is available. {exc}",
              file=sys.stderr)
        return 1
    for problem in problems:
        print(problem, file=sys.stderr)
    for section in existing:
        print(f"Already broken before this change: {section.message()}")
    summary = f"Checked links in {len(checked)} changed Markdown file(s)"
    summary = f"{summary}; {len(problems)} broken or unreadable" if problems else f"{summary}; 0 broken"
    print(f"{summary}; {len(existing)} section link(s) already broken before this change" if existing else summary)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
