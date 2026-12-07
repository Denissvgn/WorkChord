# IterationCreatePolicy

**Location:** `backend/app/schemas/iteration.py:13`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

Proposed delivery policy for a read-only preview.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `require_merged_prerequisites` | `bool` | `require_merged_prerequisites` | Yes | No | — | — | — | — |
| `prerequisite_repository` | `Optional[str]` | `prerequisite_repository` | No | Yes | `None` | max_length=255 | — | — |
| `prerequisite_branch` | `Optional[str]` | `prerequisite_branch` | No | Yes | `None` | max_length=255 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationCreatePolicy (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["preview_prerequisite_policy (backend/app/routers/iterations.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iterations.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `prerequisite_branch`, `prerequisite_repository`, `require_merged_prerequisites` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preview_prerequisite_policy` | type_reference | [iterations](../modules/iterations.md) | — |
