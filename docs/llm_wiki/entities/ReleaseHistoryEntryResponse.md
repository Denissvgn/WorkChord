# ReleaseHistoryEntryResponse

**Location:** `backend/app/schemas/release.py:162`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

One recorded move or archive of a release.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `kind` | `str` | `kind` | Yes | No | — | — | — | — |
| `from_project_id` | `Optional[int]` | `from_project_id` | No | Yes | `None` | — | — | — |
| `to_project_id` | `Optional[int]` | `to_project_id` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | — | — | — |
| `details` | `dict` | `details` | No | No | factory: `dict` | — | — | — |
| `recorded_by_principal_id` | `Optional[int]` | `recorded_by_principal_id` | No | Yes | `None` | — | — | — |
| `recorded_by_actor_id` | `Optional[int]` | `recorded_by_actor_id` | No | Yes | `None` | — | — | — |
| `source` | `Optional[str]` | `source` | No | Yes | `None` | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseHistoryEntryResponse (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `created_at`, `details`, `from_project_id`, `id`, `kind`, `reason`, `recorded_by_actor_id`, `recorded_by_principal_id`, `source`, `to_project_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
