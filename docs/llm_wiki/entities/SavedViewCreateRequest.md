# SavedViewCreateRequest

**Location:** `backend/app/schemas/saved_view.py:67`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_saved_view](../modules/schemas_saved_view.md)

## Description

Public API payload for creating a saved view.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `str` | `name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `description` | `Optional[str]` | `description` | No | Yes | `None` | — | — | — |
| `view_type` | `SavedViewType` | `view_type` | Yes | No | — | — | — | — |
| `scope` | `SavedViewScope` | `scope` | No | No | `SavedViewScope.PERSONAL` | — | — | — |
| `filters_json` | `Any` | `filters_json` | No | No | factory: `dict` | — | — | — |
| `sort_json` | `Any` | `sort_json` | No | No | factory: `dict` | — | — | — |
| `columns_json` | `Any` | `columns_json` | No | No | factory: `dict` | — | — | — |
| `schema_version` | `int` | `schema_version` | No | No | `1` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SavedViewCreateRequest (backend/app/schemas/saved_view.py)"]
    n1["BaseModel"]
    n2["create_saved_view (backend/app/routers/saved_views.py)"]
    n3["backend/app/schemas/__init__.py"]
    n4["SavedViewService.create_for_session (backend/app/services/saved_view_service.py)"]
    n5["test_repair_changes_only_descriptions_that_still_hold_a_released_default (backend/tests/test_saved_view_service.py)"]
    n6["test_task_milestone_and_attention_filters_persist_in_saved_view (backend/tests/test_saved_view_service.py)"]
    n7["test_task_planning_issue_filter_persists_in_saved_view (backend/tests/test_saved_view_service.py)"]
    n8["test_triage_view_keeps_every_filter_and_reads_an_older_view_with_defaults (backend/tests/test_saved_view_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_saved_view.md"
    click n2 "../modules/saved_views.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/saved_view_service.md"
    click n5 "../modules/test_saved_view_service.md"
    click n6 "../modules/test_saved_view_service.md"
    click n7 "../modules/test_saved_view_service.md"
    click n8 "../modules/test_saved_view_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_saved_view](../modules/schemas_saved_view.md) | 0 | `columns_json`, `description`, `filters_json`, `name`, `schema_version`, `scope`, `sort_json`, `view_type` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `create_saved_view` | type_reference | [saved_views](../modules/saved_views.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `SavedViewService.create_for_session` | type_reference | [saved_view_service](../modules/saved_view_service.md) | — |
| `test_repair_changes_only_descriptions_that_still_hold_a_released_default` | call | [test_saved_view_service](../modules/test_saved_view_service.md) | 1 |
| `test_task_milestone_and_attention_filters_persist_in_saved_view` | call | [test_saved_view_service](../modules/test_saved_view_service.md) | 1 |
| `test_task_planning_issue_filter_persists_in_saved_view` | call | [test_saved_view_service](../modules/test_saved_view_service.md) | 1 |
| `test_triage_view_keeps_every_filter_and_reads_an_older_view_with_defaults` | call | [test_saved_view_service](../modules/test_saved_view_service.md) | 1 |
