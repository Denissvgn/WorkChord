# merge_approval_service Module

**Path:** `backend/app/services/merge_approval_service.py`

## Description

Record, read and redeem an independent approval that waits for the delivery merge.

An assigned verifier's pass on work whose delivery pull request is not verified
as merged keeps the task in Implemented. Its evidence is kept as a pending
approval of the exact submitted candidate. After WorkChord observes the merge of
that candidate into the intended target, the same reviewer closes the task from
the receipt; the closure records one accepted review on the exact delivery.

A receipt never closes anything by itself, and a merge never closes anything by
itself. A receipt is stale once the task's sealed context (brief, evidence,
artifact revision, status, ...) or its latest submission changed after the
approval: provider observations of the pull request change neither.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.commands` | `PlanningConflict` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.schemas.agent` | `AgentMergeApprovalReceipt` |
| `app.services.delivery_merge_gate` | `current_submission`, `merge_hold` |
| `app.services.execution_planning_window` | `task_context` |
| `app.services.identity_service` | `acting_principal_id` |
| `app.utils.github_links` | `parse_github_url`, `pull_request_key` |
| `app.utils.time` | `utc_now` |
| `sqlalchemy` | `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/models/task_merge_approval.py"]
    n2["backend/app/schemas/agent.py"]
    n3["backend/app/services/agent_work_service.py"]
    n4["backend/app/services/delivery_merge_gate.py"]
    n5["backend/app/services/execution_planning_window.py"]
    n6["backend/app/services/github_reconciliation_service.py"]
    n7["backend/app/services/identity_service.py"]
    n8["backend/app/services/merge_approval_service.py"]
    n9["backend/app/utils/github_links.py"]
    n10["backend/app/utils/time.py"]
    n0 --> n5
    n1 --> n10
    n2 --> n9
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n0
    n4 --> n6
    n4 --> n9
    n5 --> n10
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n7 --> n0
    n7 --> n10
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n8 --> n9
    n8 --> n10
    click n0 "../modules/commands.md"
    click n1 "../modules/task_merge_approval.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/delivery_merge_gate.md"
    click n5 "../modules/execution_planning_window.md"
    click n6 "../modules/github_reconciliation_service.md"
    click n7 "../modules/identity_service.md"
    click n8 "../modules/merge_approval_service.md"
    click n9 "../modules/github_links.md"
    click n10 "../modules/time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [github_reconciliation_service](../modules/github_reconciliation_service.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [task_merge_approval](../modules/task_merge_approval.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [delivery_merge_gate](../modules/delivery_merge_gate.md) |
| Outbound | [execution_planning_window](../modules/execution_planning_window.md) |
| Outbound | [identity_service](../modules/identity_service.md) |
| Outbound | [github_links](../modules/github_links.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `stale_reasons` | *(async)* `(db, task, approval: TaskMergeApproval) -> list[str]` | — | Why this approval can no longer close the task; empty while it still describes the current work. |
| `receipt` | *(async)* `(db, task, approval: TaskMergeApproval) -> AgentMergeApprovalReceipt` | — | — |
| `latest_for_assignment` | *(async)* `(db, assignment_id: int, actor_id: int) -> Optional[TaskMergeApproval]` | — | — |
| `latest_for_task` | *(async)* `(db, task_id: int) -> Optional[TaskMergeApproval]` | — | — |
| `record_approval` | *(async)* `(db, *, task, assignment, actor, data, candidate, submitted_run, hold) -> TaskMergeApproval` | — | Keep a verified pass of the exact candidate without closing the task. |
| `approval_event` | `(approval: TaskMergeApproval, hold: dict[str, Any], *, task_version: int, rationale: str) -> dict[str, Any]` | — | — |
| `require_redeemable` | `(approval: Optional[TaskMergeApproval], reasons: list[str]) -> TaskMergeApproval` | — | — |
