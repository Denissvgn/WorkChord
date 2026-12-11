# PMHarnessCredential

**Location:** `backend/app/services/pm_harness_service.py:30`
**Kind:** Class
**Bases:** —
**Module:** [pm_harness_service](../modules/pm_harness_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `PMHarnessCredential` in `backend/app/services/pm_harness_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `installation_id` | `str` | *required* | — |
| `generation` | `int \| None` | `None` | — |
| `expires_at` | `datetime \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessCredential (backend/app/services/pm_harness_service.py)"]
    n1["authenticate_pm_harness (backend/app/services/pm_harness_service.py)"]
    n1 --> n0
    click n0 "../modules/pm_harness_service.md"
    click n1 "../modules/pm_harness_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pm_harness_service](../modules/pm_harness_service.md) | 0 | `expires_at`, `generation`, `installation_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `authenticate_pm_harness` | call | [pm_harness_service](../modules/pm_harness_service.md) | 1 |
