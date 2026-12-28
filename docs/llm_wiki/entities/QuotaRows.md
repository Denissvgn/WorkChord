# QuotaRows

**Location:** `backend/app/services/quota_planning.py:223`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The rows that plan by supplier quota, and each row's open tasks with the model each resolves to.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `member_ids` | `set[int]` | *required* | — |
| `choices` | `dict[int, list[tuple[Any, Optional[QuotaBasis]]]]` | *required* | — |
| `bases` | `dict[int, QuotaBasis]` | *required* | — |
| `work` | `list[Any]` | *required* | — |
| `task_bases` | `dict[int, QuotaBasis]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaRows (backend/app/services/quota_planning.py)"]
    n1["QuotaPlanner.quota_rows (backend/app/services/quota_planning.py)"]
    n1 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 0 | `bases`, `choices`, `member_ids`, `task_bases`, `work` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaPlanner.quota_rows` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `QuotaPlanner.quota_rows` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
