# RefusalNextStep

**Location:** `backend/app/schemas/task_domain.py:30`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_domain](../modules/schemas_task_domain.md)

## Description

What a person or agent may do about a refusal, from the shared refusal catalogue.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `kind` | `str` | `kind` | Yes | No | — | — | — | Stable key for the step, such as record_provenance or accept_as_owner. |
| `authority` | `str` | `authority` | Yes | No | — | — | — | Who may take the step. |
| `message` | `str` | `message` | Yes | No | — | — | — | One sentence a person can act on. |
| `commands` | `dict[str, str]` | `commands` | No | No | factory: `dict` | — | — | The REST route or MCP tool that takes the step. |
| `ui_action` | `str \| None` | `ui_action` | No | Yes | `None` | — | — | The task page form that takes the step, when there is one. |
| `remedy` | `str \| None` | `remedy` | No | Yes | `None` | — | — | Delivery merge holds only, whose one kind serves several remedies: which of them the message is. |
| `reads` | `str \| None` | `reads` | No | Yes | `None` | — | — | Delivery merge holds only: demo, off or unreadable, when the message says that this server reads no GitHub. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RefusalNextStep (backend/app/schemas/task_domain.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/merge_approval.py"]
    n3["backend/app/schemas/project_access.py"]
    n4["backend/app/schemas/supplier_quota.py"]
    n5["backend/app/schemas/task_approval.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_task_domain.md"
    click n2 "../modules/merge_approval.md"
    click n3 "../modules/schemas_project_access.md"
    click n4 "../modules/schemas_supplier_quota.md"
    click n5 "../modules/schemas_task_approval.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_domain](../modules/schemas_task_domain.md) | 0 | `authority`, `commands`, `kind`, `message`, `reads`, `remedy`, `ui_action` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `merge_approval` | import | [merge_approval](../modules/merge_approval.md) | — |
| `project_access` | import | [schemas_project_access](../modules/schemas_project_access.md) | — |
| `supplier_quota` | import | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | — |
| `task_approval` | import | [schemas_task_approval](../modules/schemas_task_approval.md) | — |
