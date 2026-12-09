# TaskActionAvailability

**Location:** `backend/app/schemas/task_domain.py:57`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_domain](../modules/schemas_task_domain.md)

## Description

_Auto-generated from `TaskActionAvailability` in `backend/app/schemas/task_domain.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `action` | `str` | `action` | Yes | No | — | — | — | — |
| `allowed` | `bool` | `allowed` | Yes | No | — | — | — | — |
| `blockers` | `list[TaskActionBlocker]` | `blockers` | No | No | factory: `list` | — | — | — |
| `holds_for_merge` | `bool` | `holds_for_merge` | No | No | `False` | — | — | accept_review only: the delivery pull request is not verified as merged, so accepting records accepted, awaiting merge; the task stays Implemented and closes when the merge is verified. |
| `merge_hold` | `Optional[dict[str, Any]]` | `merge_hold` | No | Yes | `None` | — | — | accept_review only, with holds_for_merge: why the delivery merge is not verified yet. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskActionAvailability (backend/app/schemas/task_domain.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/task_detail.py"]
    n3["build_examples (scripts/generate_mobile_contract_fixtures.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_domain.md"
    click n2 "../modules/task_detail.md"
    click n3 "../modules/generate_mobile_contract_fixtures.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_domain](../modules/schemas_task_domain.md) | 0 | `action`, `allowed`, `blockers`, `holds_for_merge`, `merge_hold` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task_detail` | import | [task_detail](../modules/task_detail.md) | — |
| `build_examples` | call | [generate_mobile_contract_fixtures](../modules/generate_mobile_contract_fixtures.md) | 2 |
