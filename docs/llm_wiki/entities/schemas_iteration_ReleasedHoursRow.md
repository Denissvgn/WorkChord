# ReleasedHoursRow

**Location:** `backend/app/schemas/iteration.py:204`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

The hours one capacity row released when its iteration closed.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `team_member_id` | `int` | `team_member_id` | Yes | No | — | — | — | — |
| `row_name` | `str` | `row_name` | Yes | No | — | — | — | — |
| `hours` | `float \| None` | `hours` | Yes | Yes | — | — | — | Calendar hours from the closing date to the planned end, after absences and dated adjustments; null when the row's calendar misses a year on those dates. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleasedHoursRow (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["IterationService._released_hours (backend/app/services/iteration_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `hours`, `row_name`, `team_member_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `IterationService._released_hours` | call | [iteration_service](../modules/iteration_service.md) | 2 |
| `IterationService._released_hours` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
