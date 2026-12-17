#!/usr/bin/env python3
"""Fail when a changed Markdown document links to a repository file that does not exist.

Checks relative links only (external URLs, mail links and same-page anchors are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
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
from collections import deque
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys

LINK_PATTERN = re.compile(r'!?\[[^\]]*\]\((<[^<>\n]*>|[^)\s]+)(?:\s+"[^"]*")?\)')
SKIPPED_PREFIXES = ("http://", "https://", "mailto:", "#", "tel:")
WIKI_PREFIX = "docs/llm_wiki/"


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
                        checkout = _git_revision(root, "rev-parse", "--show-toplevel", quiet=True)
                        link_root = Path(checkout) if checkout else root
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
    parser = argparse.ArgumentParser(description="Check relative links in the Markdown files changed between two commits.")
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
    checked = [p for p in paths if p.endswith(".md") and not p.startswith(WIKI_PREFIX)]
    try:
        problems = broken_links(root, checked, head)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Could not read the repository tree at {head}. Check that the requested revision is available. {exc}",
              file=sys.stderr)
        return 1
    for problem in problems:
        print(problem, file=sys.stderr)
    summary = f"Checked links in {len(checked)} changed Markdown file(s)"
    print(f"{summary}; {len(problems)} broken or unreadable" if problems else f"{summary}; 0 broken")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
