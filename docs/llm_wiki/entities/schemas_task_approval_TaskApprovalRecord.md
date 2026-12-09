# TaskApprovalRecord

**Location:** `backend/app/schemas/task_approval.py:41`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

_Auto-generated from `TaskApprovalRecord` in `backend/app/schemas/task_approval.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `approver_name` | `str` | `approver_name` | Yes | No | — | — | — | — |
| `approver_principal_id` | `Optional[int]` | `approver_principal_id` | No | Yes | `None` | — | — | — |
| `approved_on` | `date` | `approved_on` | Yes | No | — | — | — | — |
| `task_version` | `int` | `task_version` | Yes | No | — | — | — | — |
| `brief_revision` | `int` | `brief_revision` | Yes | No | — | — | — | — |
| `artifact_revision` | `int` | `artifact_revision` | Yes | No | — | — | — | — |
| `note` | `Optional[str]` | `note` | No | Yes | `None` | — | — | — |
| `reason` | `str` | `reason` | Yes | No | — | — | — | Why the recorder recorded the approval. |
| `recorded_by_kind` | `Literal['person', 'operator_key', 'local_operator', 'pm_agent']` | `recorded_by_kind` | Yes | No | — | — | — | person: a signed-in workspace owner or operator; operator_key: the operator API key; local_operator: a trusted-local browser with confirmed admin access; pm_agent: the project's PM agent. Each records the approval on the owner's instruction. |
| `recorded_by_principal_id` | `Optional[int]` | `recorded_by_principal_id` | No | Yes | `None` | — | — | — |
| `recorded_by_actor_id` | `Optional[int]` | `recorded_by_actor_id` | No | Yes | `None` | — | — | — |
| `recorded_by_name` | `Optional[str]` | `recorded_by_name` | No | Yes | `None` | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `current` | `bool` | `current` | Yes | No | — | — | — | Recorded at the task's current brief and artifact revisions. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalRecord (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_task_approval (backend/app/routers/task_domain.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_approval.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 0 | `approved_on`, `approver_name`, `approver_principal_id`, `artifact_revision`, `brief_revision`, `created_at`, `current`, `id`, `note`, `reason`, `recorded_by_actor_id`, `recorded_by_kind` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_task_approval` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
