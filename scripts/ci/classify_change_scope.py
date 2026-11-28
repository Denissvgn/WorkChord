#!/usr/bin/env python3
"""Decide whether a CI run covers documentation-only changes.

Documentation-only changes run the documentation checks instead of the build
and test jobs. A change qualifies only when every changed path is under
``docs/`` or is a Markdown file at the repository root, and none of those paths
is a document that a full-pipeline check or test reads: the PostgreSQL
documentation set (including ``README.md``) and the evidence documents listed in
``config/model-aware-routing-closeout.json``.
Anything else, and any doubt (unknown event, missing base commit, git failure,
empty change), runs the full pipeline.

Usage in GitHub Actions: write the printed ``docs_only=...`` line to
``$GITHUB_OUTPUT``. Inputs come from the environment: ``EVENT_NAME``,
``BASE_SHA`` and ``HEAD_SHA``.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.ci_scope import INVENTORY_PATH, POSTGRESQL_DOCUMENTS, documentation_path, inventory_documents
from app.ci_scope import changed_paths as diff_paths, docs_only as classify_paths

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CLOSEOUT_INVENTORY = REPOSITORY_ROOT / INVENTORY_PATH


def _inventory_documents(inventory: Path) -> frozenset[str]:
    return inventory_documents(inventory.read_bytes())


CHECKED_DOCUMENTS = frozenset(POSTGRESQL_DOCUMENTS) | _inventory_documents(CLOSEOUT_INVENTORY)
CLASSIFIED_EVENTS = frozenset({"pull_request", "push"})
ZERO_SHA = "0" * 40


def is_documentation(path: str) -> bool:
    """Return True when a changed path is documentation that no check reads."""
    return path not in CHECKED_DOCUMENTS and documentation_path(path)


def docs_only(paths: list[str]) -> bool:
    """Return True only for a non-empty change made entirely of documentation."""
    return classify_paths(paths, CHECKED_DOCUMENTS)


def changed_paths(base_sha: str, head_sha: str) -> list[str] | None:
    """Return the paths changed between the merge base and the head, or None."""
    if not base_sha or not head_sha or base_sha == ZERO_SHA:
        return None
    try:
        return diff_paths(base_sha, head_sha, Path.cwd())
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Change scope unavailable: {exc}", file=sys.stderr)
        return None


def classify(event_name: str, base_sha: str, head_sha: str) -> bool:
    if event_name not in CLASSIFIED_EVENTS:
        return False
    paths = changed_paths(base_sha, head_sha)
    if paths is None:
        return False
    return docs_only(paths)


def main() -> int:
    result = classify(
        os.environ.get("EVENT_NAME", ""),
        os.environ.get("BASE_SHA", ""),
        os.environ.get("HEAD_SHA", ""),
    )
    print(f"docs_only={'true' if result else 'false'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
