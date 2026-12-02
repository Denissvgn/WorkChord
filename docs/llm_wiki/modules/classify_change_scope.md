# classify_change_scope Module

**Path:** `scripts/ci/classify_change_scope.py`

## Description

Decide whether a CI run covers documentation-only changes.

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

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.ci_scope` | `INVENTORY_PATH`, `POSTGRESQL_DOCUMENTS`, `documentation_path`, `inventory_documents`, `changed_paths`, `docs_only` |
| `collections.abc` | `Callable` |
| `http.client` | `http.client` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `urllib.parse` | `urllib.parse` |
| `urllib.request` | `urllib.request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/ci_scope.py"]
    n1["scripts/ci/classify_change_scope.py"]
    n1 --> n0
    click n0 "../modules/ci_scope.md"
    click n1 "../modules/classify_change_scope.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ci_scope](../modules/ci_scope.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_inventory_documents` | `(inventory: Path) -> frozenset[str]` | — | — |
| `is_documentation` | `(path: str) -> bool` | — | Return True when a changed path is documentation that no check reads. |
| `docs_only` | `(paths: list[str]) -> bool` | — | Return True only for a non-empty change made entirely of documentation. |
| `changed_paths` | `(base_sha: str, head_sha: str) -> list[str] \| None` | — | Return the paths changed between the merge base and the head, or None. |
| `_api_get` | `(url: str, token: str) -> object` | — | — |
| `_workflow_path` | `(workflow_ref: str) -> str` | — | Return the workflow file path from ``owner/repo/path@ref``, or ''. |
| `predecessor_ran_full` | `(runs: object, jobs_for: Callable[[int], object], workflow_path: str) -> bool` | — | Return True only when the newest push run of this workflow was a green full run. |
| `predecessor_is_full_success` | `(base_sha: str) -> bool` | — | Look up the preceding commit's CI run through the read-only Actions API. |
| `classify` | `(event_name: str, base_sha: str, head_sha: str, predecessor_ok: Callable[[str], bool] = predecessor_is_full_success) -> bool` | — | — |
| `main` | `() -> int` | — | — |
