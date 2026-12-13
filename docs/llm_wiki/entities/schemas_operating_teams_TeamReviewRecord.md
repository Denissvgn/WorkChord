# TeamReviewRecord

**Location:** `backend/app/schemas/operating_teams.py:58`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

Display context for one entry in an operator's transition report.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `description` | `str \| None` | `description` | No | Yes | `None` | — | — | — |
| `initiative_name` | `str \| None` | `initiative_name` | No | Yes | `None` | — | — | — |
| `project_id` | `int \| None` | `project_id` | No | Yes | `None` | — | — | — |
| `project_name` | `str \| None` | `project_name` | No | Yes | `None` | — | — | — |
| `iteration_id` | `int \| None` | `iteration_id` | No | Yes | `None` | — | — | — |
| `iteration_name` | `str \| None` | `iteration_name` | No | Yes | `None` | — | — | — |
| `role` | `str \| None` | `role` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamReviewRecord (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["transition_report (backend/app/services/operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `description`, `id`, `initiative_name`, `iteration_id`, `iteration_name`, `name`, `project_id`, `project_name`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `transition_report` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
