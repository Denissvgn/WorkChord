# QuotaPlan

**Location:** `backend/app/services/quota_planning.py:141`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

**Decorators:** `@dataclass`

## Description

The quota view of one iteration: which rows plan by quota, per-model utilization and the issues.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `review_weights` | `dict[tuple[int, int], Decimal]` | `field(default_factory=dict, repr=False)` | — |
| `bases` | `dict[int, QuotaBasis]` | `field(default_factory=dict)` | — |
| `member_ids` | `set[int]` | `field(default_factory=set)` | — |
| `utilization` | `list[dict[str, Any]]` | `field(default_factory=list)` | — |
| `issues` | `list[dict[str, Any]]` | `field(default_factory=list)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `profile_ids` | `() -> set[int]` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaPlan (backend/app/services/quota_planning.py)"]
    n1["IterationModelTargetService._plan (backend/app/services/quota_planning.py)"]
    n2["QuotaPlanner.plan (backend/app/services/quota_planning.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/quota_planning.md"
    click n2 "../modules/quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 1 | `bases`, `issues`, `member_ids`, `review_weights`, `utilization` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `IterationModelTargetService._plan` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner.plan` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `QuotaPlanner.plan` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
