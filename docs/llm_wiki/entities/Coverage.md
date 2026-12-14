# Coverage

**Location:** `backend/app/services/quota_coverage.py:24`
**Kind:** Class
**Bases:** —
**Module:** [quota_coverage](../modules/quota_coverage.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Coverage` in `backend/app/services/quota_coverage.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `mode` | `QuotaMode \| None` | *required* | — |
| `account_id` | `int \| None` | *required* | — |
| `reason` | `str \| None` | *required* | — |
| `revision` | `str` | *required* | — |
| `catalog_key` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Coverage (backend/app/services/quota_coverage.py)"]
    n1["_Snapshot.complete (backend/app/services/quota_coverage.py)"]
    n2["_Snapshot.resolve (backend/app/services/quota_coverage.py)"]
    n3["require_coverage (backend/app/services/quota_coverage.py)"]
    n4["resolve_coverage (backend/app/services/quota_coverage.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/quota_coverage.md"
    click n1 "../modules/quota_coverage.md"
    click n2 "../modules/quota_coverage.md"
    click n3 "../modules/quota_coverage.md"
    click n4 "../modules/quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_coverage](../modules/quota_coverage.md) | 0 | `account_id`, `catalog_key`, `mode`, `reason`, `revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_Snapshot.complete` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
| `_Snapshot.resolve` | call | [quota_coverage](../modules/quota_coverage.md) | 4 |
| `_Snapshot.resolve` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
| `require_coverage` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
| `resolve_coverage` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
