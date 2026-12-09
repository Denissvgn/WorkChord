# _CloseRefused

**Location:** `backend/app/services/merge_approval_service.py:250`
**Kind:** Class
**Bases:** `Exception`
**Module:** [merge_approval_service](../modules/merge_approval_service.md)

## Description

_Auto-generated from `_CloseRefused` in `backend/app/services/merge_approval_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CloseRefused (backend/app/services/merge_approval_service.py)"]
    n1["Exception"]
    n2["close_on_verified_merge (backend/app/services/merge_approval_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/merge_approval_service.md"
    click n2 "../modules/merge_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_approval_service](../modules/merge_approval_service.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `close_on_verified_merge` | call | [merge_approval_service](../modules/merge_approval_service.md) | 1 |
