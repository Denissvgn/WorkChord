# AggregateVersionConflict

**Location:** `backend/app/commands.py:45`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [commands](../modules/commands.md)

## Description

_Auto-generated from `AggregateVersionConflict` in `backend/app/commands.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(iteration_id: int, expected: int, current: int)` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AggregateVersionConflict (backend/app/commands.py)"]
    n1["RuntimeError"]
    n2["lock_iterations (backend/app/commands.py)"]
    n3["aggregate_version_conflict (backend/app/main.py)"]
    n4["backend/app/mcp_server.py"]
    n5["get_tasks_text_context (backend/app/routers/tasks.py)"]
    n6["HierarchyRepairService.repair (backend/app/services/hierarchy_repair_service.py)"]
    n7["backend/app/services/import_review_service.py"]
    n8["backend/tests/test_annual_calendar_work_control.py"]
    n9["backend/tests/test_planning_input_context.py"]
    n10["backend/tests/test_profile_merge.py"]
    n11["backend/tests/test_shared_profile_revisions.py"]
    n12["backend/tests/test_unused_allocation.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/commands.md"
    click n2 "../modules/commands.md"
    click n3 "../modules/app_main.md"
    click n4 "../modules/mcp_server.md"
    click n5 "../modules/tasks.md"
    click n6 "../modules/hierarchy_repair_service.md"
    click n7 "../modules/import_review_service.md"
    click n8 "../modules/test_annual_calendar_work_control.md"
    click n9 "../modules/test_planning_input_context.md"
    click n10 "../modules/test_profile_merge.md"
    click n11 "../modules/test_shared_profile_revisions.md"
    click n12 "../modules/test_unused_allocation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [commands](../modules/commands.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lock_iterations` | call | [commands](../modules/commands.md) | 3 |
| `aggregate_version_conflict` | type_reference | [app_main](../modules/app_main.md) | — |
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `get_tasks_text_context` | call | [tasks](../modules/tasks.md) | 1 |
| `HierarchyRepairService.repair` | call | [hierarchy_repair_service](../modules/hierarchy_repair_service.md) | 1 |
| `import_review_service` | import | [import_review_service](../modules/import_review_service.md) | — |
| `test_annual_calendar_work_control` | import | [test_annual_calendar_work_control](../modules/test_annual_calendar_work_control.md) | — |
| `test_planning_input_context` | import | [test_planning_input_context](../modules/test_planning_input_context.md) | — |
| `test_profile_merge` | import | [test_profile_merge](../modules/test_profile_merge.md) | — |
| `test_shared_profile_revisions` | import | [test_shared_profile_revisions](../modules/test_shared_profile_revisions.md) | — |
| `test_unused_allocation` | import | [test_unused_allocation](../modules/test_unused_allocation.md) | — |
