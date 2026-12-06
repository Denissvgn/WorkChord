# AgentMergeApprovalReceipt

**Location:** `backend/app/schemas/agent.py:1347`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

A non-closing independent approval of one exact submitted candidate, waiting for its merge.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `assignment_id` | `int` | `assignment_id` | Yes | No | — | — | — | — |
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `state` | `Literal['pending', 'closed', 'stale']` | `state` | Yes | No | — | — | — | pending waits for a verified merge, closed closed the task, stale can never close it because the task's context or submission changed after the approval. |
| `stale_reasons` | `list[str]` | `stale_reasons` | No | No | factory: `list` | — | — | — |
| `close_ready` | `bool` | `close_ready` | Yes | No | — | — | — | The reviewer can close the task from this receipt now. |
| `merge_hold` | `Optional[dict[str, Any]]` | `merge_hold` | No | Yes | `None` | — | — | Why the delivery pull request does not count as merged yet; null once WorkChord verified the merge. |
| `reviewed_task_version` | `int` | `reviewed_task_version` | Yes | No | — | — | — | — |
| `brief_revision` | `int` | `brief_revision` | Yes | No | — | — | — | — |
| `artifact_revision` | `int` | `artifact_revision` | Yes | No | — | — | — | — |
| `run_id` | `Optional[int]` | `run_id` | No | Yes | `None` | — | — | — |
| `candidate_digest` | `Optional[str]` | `candidate_digest` | No | Yes | `None` | — | — | — |
| `commit_sha` | `Optional[str]` | `commit_sha` | No | Yes | `None` | — | — | — |
| `pr_url` | `Optional[str]` | `pr_url` | No | Yes | `None` | — | — | — |
| `hold_reason` | `str` | `hold_reason` | Yes | No | — | — | — | The merge hold recorded when the approval was made. |
| `closed_task_version` | `Optional[int]` | `closed_task_version` | No | Yes | `None` | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `closed_at` | `Optional[datetime]` | `closed_at` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentMergeApprovalReceipt (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["get_my_merge_approval (backend/app/routers/agent.py)"]
    n3["AgentWorkService.get_merge_approval (backend/app/services/agent_work_service.py)"]
    n4["receipt (backend/app/services/merge_approval_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/merge_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `actor_id`, `artifact_revision`, `assignment_id`, `brief_revision`, `candidate_digest`, `close_ready`, `closed_at`, `closed_task_version`, `commit_sha`, `created_at`, `hold_reason`, `id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_my_merge_approval` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.get_merge_approval` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `receipt` | call | [merge_approval_service](../modules/merge_approval_service.md) | 1 |
| `receipt` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
