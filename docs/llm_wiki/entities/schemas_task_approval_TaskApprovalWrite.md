# TaskApprovalWrite

**Location:** `backend/app/schemas/task_approval.py:11`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_approval](../modules/schemas_task_approval.md)

## Description

Record that the owner approved this task, on the owner's instruction.

The reason is the command reason: send it here or in the X-Command-Reason header.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `strip_blank` | field | approver_name, note, reason | after | — |
| `names_the_approver` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `approver_name` | `Optional[str]` | `approver_name` | No | Yes | `None` | max_length=255 | — | Who approved. Optional when approver_principal_id names them; their display name is used then. |
| `approver_principal_id` | `Optional[int]` | `approver_principal_id` | No | Yes | `None` | ge=1 | — | The approving person's principal, when they have one. |
| `approved_on` | `Optional[date]` | `approved_on` | No | Yes | `None` | — | — | The day the owner approved; today when left out. Never in the future. |
| `brief_revision` | `int` | `brief_revision` | Yes | No | — | ge=0 | — | The task's brief revision the owner approved; it must be the current one. |
| `artifact_revision` | `int` | `artifact_revision` | Yes | No | — | ge=0 | — | The task's artifact revision the owner approved; it must be the current one. |
| `note` | `Optional[str]` | `note` | No | Yes | `None` | max_length=4000 | — | What the owner approved, in their words or a summary. |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | max_length=2000 | — | Why this approval is recorded. Required here or in the X-Command-Reason header. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `strip_blank` | `(value)` | `@field_validator('approver_name', 'note', 'reason')`, `@classmethod` | — |
| `names_the_approver` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalWrite (backend/app/schemas/task_approval.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_task_approval (backend/app/routers/task_domain.py)"]
    n4["test_an_agent_dependant_waits_for_the_approval_then_begins (backend/tests/test_task_approvals.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_task_approval.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/test_task_approvals.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_approval](../modules/schemas_task_approval.md) | 2 | `approved_on`, `approver_name`, `approver_principal_id`, `artifact_revision`, `brief_revision`, `note`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_task_approval` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `test_an_agent_dependant_waits_for_the_approval_then_begins` | call | [test_task_approvals](../modules/test_task_approvals.md) | 1 |
