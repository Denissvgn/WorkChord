#!/usr/bin/env python3
"""Fail when a changed Markdown document links to a repository file that does not exist.

Checks relative links only (external URLs, mail links and same-page anchors are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
Generated wiki pages under ``docs/llm_wiki/`` are left to the wiki tooling.
Use ``--base`` and ``--head`` (refs or commits, diffed from their merge base) to check
a committed branch locally. Without a base input, use the merge base of
``origin/main`` and the requested head. Positional paths check exactly those
files. Unknown options, unresolvable refs and missing paths exit non-zero.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

from classify_change_scope import changed_paths

LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SKIPPED_PREFIXES = ("http://", "https://", "mailto:", "#", "tel:")
WIKI_PREFIX = "docs/llm_wiki/"


def broken_links(root: Path, relative_paths: list[str]) -> list[str]:
    problems: list[str] = []
    for relative in relative_paths:
        if not relative.endswith(".md") or relative.startswith(WIKI_PREFIX):
            continue
        source = root / relative
        if not source.is_file():
            continue  # deleted in this change
        for target in LINK_PATTERN.findall(source.read_text(encoding="utf-8")):
            if target.startswith(SKIPPED_PREFIXES) or "://" in target:
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (root / path_part.lstrip("/")) if path_part.startswith("/") else (source.parent / path_part)
            if not resolved.exists():
                problems.append(f"{relative}: link target does not exist: {target}")
    return problems


def _git_revision(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Could not run git {args[0]}: {exc}", file=sys.stderr)
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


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
        paths = changed_paths(base, head)
        if paths is None:
            print("Could not determine the changed files. Fetch the shared history or pass explicit paths.",
                  file=sys.stderr)
            return 1
    problems = broken_links(root, paths)
    for problem in problems:
        print(problem, file=sys.stderr)
    checked = [p for p in paths if p.endswith(".md") and not p.startswith(WIKI_PREFIX)]
    print(f"Checked links in {len(checked)} changed Markdown file(s); {len(problems)} broken")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
