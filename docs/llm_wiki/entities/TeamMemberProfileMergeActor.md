# TeamMemberProfileMergeActor

**Location:** `backend/app/schemas/team.py:361`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

An agent actor of the merged profile; it moves with its model bindings, quota account and assignments.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `role` | `str` | `role` | Yes | No | — | — | — | — |
| `enabled` | `bool` | `enabled` | Yes | No | — | — | — | — |
| `models` | `list[str]` | `models` | No | No | factory: `list` | — | — | — |
| `supplier_account_id` | `Optional[int]` | `supplier_account_id` | No | Yes | `None` | — | — | — |
| `live_assignments` | `int` | `live_assignments` | No | No | `0` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergeActor (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_team.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `display_name`, `enabled`, `id`, `live_assignments`, `models`, `name`, `role`, `supplier_account_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
