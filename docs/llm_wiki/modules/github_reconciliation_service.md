# github_reconciliation_service Module

**Path:** `backend/app/services/github_reconciliation_service.py`

## Description

Reconcile what a task submitted with what GitHub currently shows for its pull requests.

The read model compares the commit each run submitted with the observed head,
checks, merge or unmerged closure, and the review state, and names who acts
next. Catch-up refreshes the task's own pull request links from GitHub for
events a deployment never received. Observing a merge never accepts or closes a
task: acceptance stays with the independent reviewer's verdict.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.services` | `delivery_time_github`, `merge_approval_service` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.external_link_service` | `ExternalLinkService`, `ExternalLinkValidationError`, `current_link_observation` |
| `app.services.github_status_service` | `GitHubStatusService`, `github_reads_refusal`, `parse_github_time`, `stored_error_code` |
| `app.services.review_provenance` | `compatibility_submission_candidate`, `latest_submitted_run`, `worker_submission_receipt` |
| `app.services.task_replacement_service` | `relation_for` |
| `app.services.task_review_projection` | `has_current_acceptance` |
| `app.sql_semantics` | `json_text_field` |
| `app.utils.github_links` | `GitHubLinkError`, `commit_url_sha`, `full_commit_sha`, `parse_github_url`, `pull_request_key` |
| `contextlib` | `aclosing` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/github_reconciliation_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/github_reconciliation_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (21) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHubReconciliationService](../entities/GitHubReconciliationService.md) | 228 | — | Read and catch up the GitHub reconciliation of one task. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_same_repository` | `(commit_url: Optional[str], pull_key: Optional[str]) -> bool` | — | Whether a commit URL is in the repository of a pull request key (``owner/repo#n``, casefolded). |
| `pull_state` | `(status: Optional[str]) -> str` | — | open, draft, merged, closed_unmerged, or unobserved. |
| `pull_merge_matches` | `(state: str, base_ref: Optional[str], merge_sha: Optional[str], branch: str) -> bool` | — | A merge needs a recorded merge commit and the exact intended base ref. |
| `_accepted_selection` | *(async)* `(db, task)` | — | Find the fulfilled assignment for the reviewer and resulting verdict revision. |
| `observations_keep_acceptance` | *(async)* `(db, task: Task, observations: list[tuple[ExternalLink, dict]]) -> bool` | — | Compare the verified, locked PR rows to the evidence for the locked task. |
| `linked_pull_keeps_acceptance` | *(async)* `(db, task: Task, url: str) -> bool` | — | Whether linking this pull request to the locked, accepted task records only delivery evidence. |
| `_matches_reviewed_candidate` | *(async)* `(db, task, selection, link, head)` | — | — |
| `_matches_submission` | *(async)* `(db, task, link, only_link, head, *, secondary = False)` | — | — |
