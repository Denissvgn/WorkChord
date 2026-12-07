# TaskStatusChange

**Location:** `backend/app/schemas/task.py:441`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

Request for changing task status.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `status` | `TaskStatus` | `status` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | max_length=500 | — | Reason for status change |
| `expected_version` | `Optional[int]` | `expected_version` | No | Yes | `None` | ge=1 | — | — |
| `brief_revision` | `Optional[int]` | `brief_revision` | No | Yes | `None` | ge=0 | — | With artifact_revision, evidence, reason and expected_version, closes as an accepting review (the same as POST /api/tasks/{task_id}/review). Closing without them is refused. |
| `artifact_revision` | `Optional[int]` | `artifact_revision` | No | Yes | `None` | ge=0 | — | — |
| `evidence` | `Optional[str]` | `evidence` | No | Yes | `None` | max_length=8000 | — | Review evidence for an accepting close. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskStatusChange (backend/app/schemas/task.py)"]
    n1["BaseModel"]
    n2["_close_as_review (backend/app/routers/tasks.py)"]
    n3["change_task_status (backend/app/routers/tasks.py)"]
    n4["backend/tests/test_client_contract.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_task.md"
    click n2 "../modules/tasks.md"
    click n3 "../modules/tasks.md"
    click n4 "../modules/test_client_contract.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task](../modules/schemas_task.md) | 0 | `artifact_revision`, `brief_revision`, `evidence`, `expected_version`, `reason`, `status` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_close_as_review` | type_reference | [tasks](../modules/tasks.md) | — |
| `change_task_status` | type_reference | [tasks](../modules/tasks.md) | — |
| `test_client_contract` | import | [test_client_contract](../modules/test_client_contract.md) | — |
