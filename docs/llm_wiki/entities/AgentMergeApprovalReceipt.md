# AgentMergeApprovalReceipt

**Location:** `backend/app/schemas/merge_approval.py:11`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [merge_approval](../modules/merge_approval.md)

## Description

A non-closing independent approval of one exact submitted candidate, waiting for its merge.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `approver_kind` | `Literal['agent', 'person', 'operator']` | `approver_kind` | No | No | `'agent'` | — | — | agent: an assigned verifier, which closes the task from this receipt after the merge. person: the independent reviewer. operator: an accountable review override with its recorded reason. A person's or operator's approval closes the task when WorkChord verifies the merge; work that depends on it starts only after that. |
| `assignment_id` | `Optional[int]` | `assignment_id` | No | Yes | `None` | — | — | The review assignment of an agent's approval. |
| `actor_id` | `Optional[int]` | `actor_id` | No | Yes | `None` | — | — | The verifier actor of an agent's approval. |
| `principal_id` | `Optional[int]` | `principal_id` | No | Yes | `None` | — | — | The principal the approval is attributed to. |
| `override_reason` | `Optional[str]` | `override_reason` | No | Yes | `None` | — | — | An operator's recorded reason for the override. |
| `state` | `Literal['pending', 'closed', 'stale']` | `state` | Yes | No | — | — | — | pending waits for a verified merge, closed closed the task, stale can never close it because the task's context or submission changed after the approval, or because the delivery is not identified. |
| `stale_reasons` | `list[str]` | `stale_reasons` | No | No | factory: `list` | — | — | Why the approval is stale: task_not_implemented, evidence_changed, task_context_changed, submission_changed, or delivery_unidentified when the approval or the submission names no single pull request and full commit. |
| `next_step` | `Optional[RefusalNextStep]` | `next_step` | No | Yes | `None` | — | — | How to resubmit and review the work again when the delivery is not identified; null otherwise. |
| `close_ready` | `bool` | `close_ready` | Yes | No | — | — | — | The task can close from this receipt now. |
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
    n0["AgentMergeApprovalReceipt (backend/app/schemas/merge_approval.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/agent.py"]
    n3["backend/app/schemas/task.py"]
    n4["receipt (backend/app/services/merge_approval_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/merge_approval.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/schemas_task.md"
    click n4 "../modules/merge_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_approval](../modules/merge_approval.md) | 0 | `actor_id`, `approver_kind`, `artifact_revision`, `assignment_id`, `brief_revision`, `candidate_digest`, `close_ready`, `closed_at`, `closed_task_version`, `commit_sha`, `created_at`, `hold_reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent` | import | [schemas_agent](../modules/schemas_agent.md) | — |
| `task` | import | [schemas_task](../modules/schemas_task.md) | — |
| `receipt` | call | [merge_approval_service](../modules/merge_approval_service.md) | 1 |
| `receipt` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
