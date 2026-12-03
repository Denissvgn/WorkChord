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
| `app.refusal_next_steps` | `AUTHORITY_ANY`, `_step` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.github_reconciliation_service` | `_sha`, `GitHubReconciliationService`, `pull_state` |
| `app.utils.github_links` | `pull_request_key` |
| `json` | `json` |
| `sqlalchemy` | `select` |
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
| Inbound | `backend` (10) |
| Outbound | `backend` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DeliveryMergePending](../entities/DeliveryMergePending.md) | 56 | `PlanningConflict` | Acceptance refused because the delivery pull request is not verified as merged. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_sha` | `(url: Optional[str]) -> Optional[str]` | — | — |
| `project_target_branches` | *(async)* `(db, project_id: Optional[int]) -> set[str]` | — | The target branches named by the project's enabled merge rules; empty when none is named. |
| `current_submission` | *(async)* `(db, task_id: int) -> tuple[Optional[str], Optional[str]]` | — | The pull request key and commit of the task's newest submitted run. |
| `_hold` | `(task_id, reason, key, url = None, *, message_key = None, **facts)` | — | — |
| `merge_hold` | *(async)* `(db, task) -> Optional[dict[str, Any]]` | — | The reason this task cannot be accepted yet, or None when its delivery merge is verified or not required. |
| `require_merged_delivery` | *(async)* `(db, task) -> None` | — | Refuse acceptance while the task's delivery pull request is not verified as merged. |
