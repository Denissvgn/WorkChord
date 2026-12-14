# TeamTransitionReport

**Location:** `backend/app/schemas/operating_teams.py:71`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `TeamTransitionReport` in `backend/app/schemas/operating_teams.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `required` | `bool` | `required` | Yes | No | — | — | — | — |
| `unmapped_initiatives` | `list[int]` | `unmapped_initiatives` | Yes | No | — | — | — | — |
| `unmapped_projects` | `list[int]` | `unmapped_projects` | Yes | No | — | — | — | — |
| `unlinked_agents` | `list[int]` | `unlinked_agents` | Yes | No | — | — | — | — |
| `shared_profiles` | `list[int]` | `shared_profiles` | Yes | No | — | — | — | — |
| `unmapped_allocations` | `list[int]` | `unmapped_allocations` | Yes | No | — | — | — | — |
| `truncated` | `bool` | `truncated` | Yes | No | — | — | — | — |
| `records` | `dict[str, list[TeamReviewRecord]]` | `records` | No | No | factory: `dict` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamTransitionReport (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["coverage (backend/app/routers/operating_teams.py)"]
    n3["transition_report (backend/app/services/operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `records`, `required`, `shared_profiles`, `truncated`, `unlinked_agents`, `unmapped_allocations`, `unmapped_initiatives`, `unmapped_projects` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `coverage` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `transition_report` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `transition_report` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
