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

A push to main is stricter: the shortcut also needs proof that the exact
preceding commit completed a successful full run of this workflow. A newer
push can replace a pending run in the concurrency group, so a documentation-only
push may follow code whose checks never finished or failed. A missing,
in-progress, failed, canceled, documentation-only or unreadable predecessor
result runs the full pipeline.

Usage in GitHub Actions: write the printed ``docs_only=...`` line to
``$GITHUB_OUTPUT``. Inputs come from the environment: ``EVENT_NAME``,
``BASE_SHA`` and ``HEAD_SHA``; for pushes also ``GITHUB_TOKEN`` (read access to
Actions), ``GITHUB_REPOSITORY``, ``GITHUB_API_URL`` and ``GITHUB_WORKFLOW_REF``.
"""

from __future__ import annotations

from collections.abc import Callable
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.parse
import urllib.request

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
MAIN_BRANCH = "main"
GATE_JOB = "Source and build checks"
FULL_JOB = "Packaging and contracts"
DOCS_JOB = "Documentation checks"
API_TIMEOUT_SECONDS = 20
API_MAX_PAGES = 5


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


def _api_get(url: str, token: str) -> object:
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urllib.request.urlopen(request, timeout=API_TIMEOUT_SECONDS) as response:
        return json.load(response)


def _workflow_path(workflow_ref: str) -> str:
    """Return the workflow file path from ``owner/repo/path@ref``, or ''."""
    return workflow_ref.partition("@")[0].split("/", 2)[2] if workflow_ref.count("/") >= 2 else ""


def predecessor_ran_full(runs: object, jobs_for: Callable[[int], object], workflow_path: str) -> bool:
    """Return True only when the newest push run of this workflow was a green full run.

    ``runs`` is the workflow-run list for the predecessor commit. The newest
    push run on main must be completed and successful. Its jobs must show the
    full pipeline: the aggregate check and the packaging job succeeded and the
    documentation job was skipped. A documentation-only run, whose aggregate
    check is also green, therefore never counts. Any other shape is not proof.
    """
    if not workflow_path or not isinstance(runs, list):
        return False
    candidates = [
        run for run in runs
        if isinstance(run, dict) and run.get("event") == "push" and run.get("head_branch") == MAIN_BRANCH
        and str(run.get("path", "")).partition("@")[0] == workflow_path and isinstance(run.get("id"), int)
    ]
    if not candidates:
        return False
    run = max(candidates, key=lambda item: (item.get("run_number") or 0, item["id"]))
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        return False
    jobs = jobs_for(run["id"])
    if not isinstance(jobs, list):
        return False
    outcome = {job.get("name"): job.get("conclusion") for job in jobs if isinstance(job, dict)}
    return (
        outcome.get(GATE_JOB) == "success"
        and outcome.get(FULL_JOB) == "success"
        and outcome.get(DOCS_JOB) == "skipped"
    )


def predecessor_is_full_success(base_sha: str) -> bool:
    """Look up the preceding commit's CI run through the read-only Actions API."""
    token = os.environ.get("GITHUB_TOKEN", "")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    path = _workflow_path(os.environ.get("GITHUB_WORKFLOW_REF", ""))
    if not token or not repository or not path or not base_sha or base_sha == ZERO_SHA:
        return False
    root = f"{api}/repos/{repository}/actions"
    try:
        query = urllib.parse.urlencode({"head_sha": base_sha, "event": "push", "per_page": 100})
        listing = _api_get(f"{root}/runs?{query}", token)
        runs = listing.get("workflow_runs") if isinstance(listing, dict) else None

        def jobs_for(run_id: int) -> list[object] | None:
            jobs: list[object] = []
            for page in range(1, API_MAX_PAGES + 1):
                data = _api_get(f"{root}/runs/{run_id}/jobs?filter=latest&per_page=100&page={page}", token)
                batch = data.get("jobs") if isinstance(data, dict) else None
                if not isinstance(batch, list):
                    return None
                jobs.extend(batch)
                if len(batch) < 100:
                    return jobs
            return None

        return predecessor_ran_full(runs, jobs_for, path)
    except (OSError, ValueError, http.client.HTTPException) as exc:
        print(f"Predecessor evidence unavailable: {exc}", file=sys.stderr)
        return False


def classify(
    event_name: str,
    base_sha: str,
    head_sha: str,
    predecessor_ok: Callable[[str], bool] = predecessor_is_full_success,
) -> bool:
    if event_name not in CLASSIFIED_EVENTS:
        return False
    paths = changed_paths(base_sha, head_sha)
    if paths is None or not docs_only(paths):
        return False
    return event_name != "push" or predecessor_ok(base_sha)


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
