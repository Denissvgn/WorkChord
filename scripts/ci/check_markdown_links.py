#!/usr/bin/env python3
"""Fail when a changed Markdown document links to a repository file that does not exist.

Checks relative links only (external URLs, mail links and same-page anchors are
skipped) in the Markdown files changed between ``BASE_SHA`` and ``HEAD_SHA``.
Generated wiki pages under ``docs/llm_wiki/`` are left to the wiki tooling.
Use ``--base`` and ``--head`` (refs or commits, diffed from their merge base) to check
a committed branch locally; positional paths check exactly those files. Unknown
options, unresolvable refs and missing paths exit non-zero.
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


def _commit_exists(ref: str, root: Path) -> bool:
    try:
        result = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
                                cwd=root, capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Could not run git to resolve {ref!r}: {exc}", file=sys.stderr)
        return False
    return result.returncode == 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check relative links in the Markdown files changed between two commits.")
    parser.add_argument("--base", default=None,
                        help="base commit or ref; the diff is taken from the merge base with --head (default: BASE_SHA)")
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
        base = args.base if args.base is not None else os.environ.get("BASE_SHA", "")
        head = args.head if args.head is not None else (os.environ.get("HEAD_SHA") or "HEAD")
        if not base:
            print("No base commit: pass --base or set BASE_SHA", file=sys.stderr)
            return 1
        for label, ref in (("base", base), ("head", head)):
            if not _commit_exists(ref, root):
                print(f"Cannot resolve {label} {ref!r} to a commit; fetch it first", file=sys.stderr)
                return 1
        paths = changed_paths(base, head)
        if paths is None:
            print("Could not determine the changed files", file=sys.stderr)
            return 1
    problems = broken_links(root, paths)
    for problem in problems:
        print(problem, file=sys.stderr)
    checked = [p for p in paths if p.endswith(".md") and not p.startswith(WIKI_PREFIX)]
    print(f"Checked links in {len(checked)} changed Markdown file(s); {len(problems)} broken")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
