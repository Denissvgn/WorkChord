# _Instance

**Location:** `backend/app/services/quota_planning.py:186`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Instance` in `backend/app/services/quota_planning.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `starts_at` | `datetime` | *required* | — |
| `resets_at` | `datetime` | *required* | — |
| `capacity` | `Decimal` | *required* | — |
| `current` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Instance (backend/app/services/quota_planning.py)"]
    n1["QuotaPlanner._instances (backend/app/services/quota_planning.py)"]
    n1 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 0 | `capacity`, `current`, `resets_at`, `starts_at` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaPlanner._instances` | call | [quota_planning](../modules/quota_planning.md) | 2 |
