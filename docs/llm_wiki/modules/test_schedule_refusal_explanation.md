# test_schedule_refusal_explanation Module

**Path:** `backend/tests/test_schedule_refusal_explanation.py`

## Description

A refused Auto-Schedule or refused start names the profile, days and iterations in conflict.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.commands` | `PlanningConflict` |
| `app.main` | `app` |
| `app.models.task` | `Task`, `TaskStatus` |
| `app.models.team_member` | `TeamMember` |
| `app.services` | `task_status_service` |
| `app.services.capacity_service` | `CapacityService`, `CapacityService`, `CapacityService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `closed_iteration_schedule_message`, `schedule_next_step_message` |
| `app.services.task_bulk_operation_service` | `TaskBulkOperationService` |
| `app.services.task_service` | `TaskService` |
| `app.services.team_service` | `TeamService` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_schedule_refusal_explanation.py"]
    n1 --> n0
    click n1 "../modules/test_schedule_refusal_explanation.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_share_half` | *(async)* `(factory, scenario)` | — | Allocate the shared owner at 50% in both iterations, which fits their capacity. |
| `test_schedule_refusal_lists_profile_dates_and_sharing_iterations` | *(async)* `(delivery_store)` | — | — |
| `test_schedule_refuses_an_unrecognized_capacity_issue_even_with_a_rebaseline_reason` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_missing_dates_refusal_names_the_blocker_instead_of_auto_schedule` | *(async)* `(delivery_store)` | — | — |
| `test_missing_dates_refusal_leads_to_plan_when_the_schedule_can_be_applied` | *(async)* `(delivery_store)` | — | — |
| `test_bulk_status_change_uses_the_same_blocker_aware_refusal` | *(async)* `(delivery_store)` | — | — |
| `test_bulk_blockers_are_computed_once_per_iteration` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_russian_refusal_is_fully_russian` | `()` | — | — |
| `test_unexplainable_blockers_keep_the_plain_missing_dates_refusal` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_unreadable_project_iterations_are_counted_never_named` | *(async)* `(delivery_store)` | — | — |
