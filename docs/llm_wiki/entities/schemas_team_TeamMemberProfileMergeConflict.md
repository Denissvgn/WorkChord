# TeamMemberProfileMergeConflict

**Location:** `backend/app/schemas/team.py:288`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

One finding of a merge preview. A blocking finding must be resolved before the merge applies.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `code` | `str` | `code` | Yes | No | — | — | — | — |
| `blocking` | `bool` | `blocking` | Yes | No | — | — | — | — |
| `message` | `str` | `message` | Yes | No | — | — | — | — |
| `iteration_id` | `Optional[int]` | `iteration_id` | No | Yes | `None` | — | — | — |
| `iteration_name` | `Optional[str]` | `iteration_name` | No | Yes | `None` | — | — | — |
| `row_ids` | `list[int]` | `row_ids` | No | No | factory: `list` | — | — | — |
| `details` | `dict[str, Any]` | `details` | No | No | factory: `dict` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergeConflict (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_team.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `blocking`, `code`, `details`, `iteration_id`, `iteration_name`, `message`, `row_ids` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
