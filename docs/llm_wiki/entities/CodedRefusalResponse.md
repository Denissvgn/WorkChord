# CodedRefusalResponse

**Location:** `backend/app/schemas/task_domain.py:48`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_domain](../modules/schemas_task_domain.md)

## Description

The error body of a coded refusal.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `detail` | `CodedRefusal` | `detail` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CodedRefusalResponse (backend/app/schemas/task_domain.py)"]
    n1["BaseModel"]
    n2["backend/app/routers/task_domain.py"]
    n3["backend/tests/test_client_contract.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_domain.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/test_client_contract.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_domain](../modules/schemas_task_domain.md) | 0 | `detail` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `test_client_contract` | import | [test_client_contract](../modules/test_client_contract.md) | — |
