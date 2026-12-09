# _Window

**Location:** `backend/app/services/quota_planning.py:211`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Window` in `backend/app/services/quota_planning.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `key` | `str` | *required* | — |
| `instances` | `list[_Instance]` | *required* | — |
| `projected` | `Decimal` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Window (backend/app/services/quota_planning.py)"]
    n1["QuotaPlanner._drift (backend/app/services/quota_planning.py)"]
    n2["QuotaPlanner._instances (backend/app/services/quota_planning.py)"]
    n3["QuotaPlanner._shared (backend/app/services/quota_planning.py)"]
    n4["QuotaPlanner._windows (backend/app/services/quota_planning.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/quota_planning.md"
    click n2 "../modules/quota_planning.md"
    click n3 "../modules/quota_planning.md"
    click n4 "../modules/quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 0 | `instances`, `key`, `projected` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaPlanner._drift` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._instances` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `QuotaPlanner._instances` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._shared` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._windows` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
