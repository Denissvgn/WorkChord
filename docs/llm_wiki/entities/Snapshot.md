# _Snapshot

**Location:** `backend/app/services/quota_coverage.py:33`
**Kind:** Class
**Bases:** —
**Module:** [quota_coverage](../modules/quota_coverage.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `_Snapshot` in `backend/app/services/quota_coverage.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `actor` | `AgentActor` | *required* | — |
| `account` | `SupplierAccount \| None` | *required* | — |
| `bindings` | `list[tuple[AgentModelBinding, AgentModelCatalogEntry]]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `revision` | `()` | `@cached_property` | — |
| `by_id` | `()` | `@cached_property` | — |
| `resolve` | `(binding_id: int \| None = None) -> Coverage` | — | — |
| `complete` | `() -> Coverage` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Snapshot (backend/app/services/quota_coverage.py)"]
    n1["_snapshots (backend/app/services/quota_coverage.py)"]
    n1 --> n0
    click n0 "../modules/quota_coverage.md"
    click n1 "../modules/quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_coverage](../modules/quota_coverage.md) | 4 | `account`, `actor`, `bindings` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_snapshots` | call | [quota_coverage](../modules/quota_coverage.md) | 1 |
| `_snapshots` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
