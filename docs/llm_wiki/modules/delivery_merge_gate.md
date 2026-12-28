# delivery_merge_gate Module

**Path:** `backend/app/services/delivery_merge_gate.py`

## Description

Hold work whose delivery is a GitHub pull request in Implemented until that merge is verified.

A task's delivery requires a pull request when its newest submitted run names
one. A pull request that is only linked to the task, with no submission naming
it, never holds the work. The merge counts only when the linked row carries a
provider-confirmed merge observation for that pull request, the merge went into
the project's target branch when the project names one, and the merged head is
the submitted commit. Anything else (draft, open, closed without merging, never
observed, merged elsewhere, a head that is not the submission, or a submission
whose commit is unknown) is a merge hold.

A submission that names a pull request but not one full commit can never be
confirmed as merged, so it is refused for approval as well (``delivery_unidentified``)
until the work is submitted again with its commit.

The hold blocks every acceptance path: an agent verdict, a person's review or
status close, and an owner override. It never blocks a rejection, and work
whose delivery needs no pull request is unaffected.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.commands` | `PlanningConflict` |
| `app.models.agent` | `AgentRun` |
| `app.models.github` | `GitHubStatusAutomationRule` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.refusal_next_steps` | `ReviewRefused`, `AUTHORITY_ANY`, `_step` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService`, `pull_state` |
| `app.services.github_status_service` | `github_reads_refusal` |
| `app.utils.github_links` | `commit_url_sha`, `full_commit_sha`, `pull_request_key` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/delivery_merge_gate.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/delivery_merge_gate.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (21) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DeliveryMergePending](../entities/DeliveryMergePending.md) | 79 | `PlanningConflict` | Acceptance refused because the delivery pull request is not verified as merged. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `project_target_branches` | *(async)* `(db, project_id: Optional[int]) -> set[str]` | — | The target branches named by the project's enabled merge rules; empty when none is named. |
| `target_branches_by_project` | *(async)* `(db, project_ids) -> dict[int, set[str]]` | — | ``project_target_branches`` of several projects in one query; a project naming none is absent. |
| `current_submission` | *(async)* `(db, task_id: int) -> tuple[Optional[str], Optional[str]]` | — | The pull request key and commit of the task's newest submitted run. |
| `current_submissions` | *(async)* `(db, task_ids) -> dict[int, tuple[Optional[str], Optional[str]]]` | — | ``current_submission`` of several tasks in one query; a task without a submitted run is absent. |
| `submission_identity` | `(run: Optional[AgentRun]) -> tuple[Optional[str], Optional[str]]` | — | The pull request key and commit a submitted run delivers; (None, None) when it names no pull request. |
| `submitted_commit` | `(run: AgentRun) -> Optional[str]` | — | The commit a submitted run names, or None when it names none unambiguously. |
| `identified_submission` | *(async)* `(db, task) -> tuple[Optional[str], Optional[str]]` | — | ``current_submission`` for recording an approval: refused when it names a pull request but no single commit. |
| `_hold` | `(task_id, reason, key, url = None, *, message_key = None, **facts)` | — | — |
| `merge_hold` | *(async)* `(db, task) -> Optional[dict[str, Any]]` | — | The reason this task cannot be accepted yet, or None when its delivery merge is verified or not required. |
| `_without_refused_catch_up` | *(async)* `(db, hold: dict[str, Any]) -> dict[str, Any]` | — | The same hold, naming the cause instead of a catch-up where this server does not read GitHub. |
| `evaluate_delivery` | `(task_id: int, key: str, sha: Optional[str], links, targets: set[str]) -> Optional[dict[str, Any]]` | — | The hold of one submitted pull request against the task's pull request links, without reading anything. |
| `require_merged_delivery` | *(async)* `(db, task) -> None` | — | Refuse acceptance while the task's delivery pull request is not verified as merged. |
