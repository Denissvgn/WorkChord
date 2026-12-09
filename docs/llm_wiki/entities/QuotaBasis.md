# QuotaBasis

**Location:** `backend/app/services/quota_planning.py:127`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Why a profile's rows plan by quota: the agent, its account and its default model.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `profile_id` | `int` | *required* | — |
| `actor_id` | `int` | *required* | — |
| `account_id` | `int` | *required* | — |
| `catalog_entry_id` | `int` | *required* | — |
| `catalog_key` | `str` | *required* | — |
| `weight` | `Decimal` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaBasis (backend/app/services/quota_planning.py)"]
    n1["QuotaPlanner._drift (backend/app/services/quota_planning.py)"]
    n2["QuotaPlanner._shared (backend/app/services/quota_planning.py)"]
    n3["resolve_quota_profiles (backend/app/services/quota_planning.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/quota_planning.md"
    click n2 "../modules/quota_planning.md"
    click n3 "../modules/quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 0 | `account_id`, `actor_id`, `catalog_entry_id`, `catalog_key`, `profile_id`, `weight` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaPlanner._drift` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._shared` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `resolve_quota_profiles` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `resolve_quota_profiles` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
