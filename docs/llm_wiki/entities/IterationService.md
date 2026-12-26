# IterationService

**Location:** `backend/app/services/iteration_service.py:59`
**Kind:** Class
**Bases:** —
**Module:** [iteration_service](../modules/iteration_service.md)

## Description

Service for iteration operations.

Calendar reassignment refreshes nominal workday and derived effort-day values under the existing planning transaction and version reservations. Canonical hours, unknown or zero estimates, estimate provenance and actual execution records are preserved.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `_response_project` | `(iteration: Iteration) -> Optional[IterationProjectSummary]` | — | Return compact project scope data for iteration responses. |
| `to_response` | `(iteration: Iteration) -> IterationResponse` | — | Build a public iteration response with computed calendar days. |
| `_project_exists` | *(async)* `(project_id: int) -> bool` | — | Return whether a project exists without loading the full project graph. |
| `_require_project_exists` | *(async)* `(project_id: Optional[int]) -> None` | — | Validate an optional iteration project scope. |
| `_calendar_for_create` | *(async)* `(calendar_id: Optional[int], *, commit: bool = True) -> Calendar` | — | Return the selected primary calendar for an iteration. |
| `changed_calendar_selection` | *(async)* `(iteration: Iteration, data: IterationUpdate)` | — | Resolve the same proposed selection for the reservation and the update. |
| `_validate_date_range` | `(start_date: date, end_date: date) -> None` | — | Reject inverted iteration periods. |
| `_series_name` | `(base_name: str, index: int) -> str` | — | Increment a trailing number, or append a sequence number. |
| `_series_items` | `(data: IterationSeriesCreate) -> list[IterationSeriesItem]` | — | Compute all rows for a back-to-back iteration series before writing. |
| `_milestone_matches_project` | *(async)* `(milestone_id: Optional[int], project_id: int) -> bool` | — | Return whether a milestone belongs to a project. |
| `_reconcile_tasks_for_project_scope` | *(async)* `(iteration: Iteration, new_project_id: Optional[int]) -> None` | — | Apply or validate task project links when iteration scope changes. |
| `get_all` | *(async)* `() -> Sequence[Iteration]` | — | Preserve the small-workspace list contract and refuse overflow. |
| `get_page` | *(async)* `(*, limit: int, cursor_start_date: date \| None = None, cursor_id: int \| None = None) -> Sequence[Iteration]` | — | Return one stable keyset page in newest-first order. |
| `id_page` | *(async)* `(*, limit = 100, after_id = 0, upper_id = None)` | — | — |
| `get_by_id` | *(async)* `(iteration_id: int, *, refresh: bool = False) -> Iteration \| None` | — | Get iteration by ID with related data. |
| `create` | *(async)* `(data: IterationCreate, *, commit: bool = True) -> Iteration` | `@atomic_command` | Create an iteration, optionally leaving commit ownership to the caller. |
| `create_series` | *(async)* `(data: IterationSeriesCreate) -> list[Iteration]` | `@atomic_command` | Create multiple back-to-back iterations as one operation. |
| `closure_status` | *(async)* `(iteration: Iteration, included = None) -> IterationClosure` | — | — |
| `_released_hours` | *(async)* `(iteration: Iteration, effective: date) -> tuple[float \| None, list[ReleasedHoursRow]]` | — | Booked person-hours on released dates, after absences and dated adjustments, in total and per row. |
| `close` | *(async)* `(iteration_id: int) -> IterationClosure` | `@atomic_command` | — |
| `update` | *(async)* `(iteration_id: int, data: IterationUpdate, *, commit: bool = True) -> Iteration \| None` | `@schedule_input_command('iteration')` | Update an iteration, optionally leaving commit ownership to the caller. |
| `delete` | *(async)* `(iteration_id: int) -> bool` | `@schedule_input_command('iteration')` | Delete an iteration. |
| `get_summary` | *(async)* `(iteration_id: int) -> IterationSummary \| None` | — | Get iteration summary with statistics. |
| `_remaining_working_days` | `(iteration, calendar_service)` | `@staticmethod` | Working days left from today (in the iteration's zone) to its end: all of them before it starts, 0 after it ends. |
| `get_planning_readiness_summary` | *(async)* `(iteration_id: int) -> IterationPlanningReadinessSummary \| None` | — | Return bounded aggregate planning inputs without loading task graphs. |
| `_owner_approval_waits` | *(async)* `(is_planned_leaf)` | — | Count the planned leaves whose start waits for an owner's approval, with a bounded list. |
| `_undispatchable_agent_rows` | *(async)* `(iteration_id: int, is_planning_leaf)` | — | Agent rows carrying open, non-deferred leaf work that no agent can be dispatched for. |
| `_calculate_team_capacity` | *(async)* `(iteration: Iteration) -> float` | — | Calculate total team capacity for iteration. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationService (backend/app/services/iteration_service.py)"]
    n1["get_iteration (backend/app/mcp_agent_tools.py)"]
    n2["get_iteration_gantt (backend/app/mcp_agent_tools.py)"]
    n3["get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)"]
    n4["get_iteration_summary (backend/app/mcp_agent_tools.py)"]
    n5["list_iterations (backend/app/mcp_agent_tools.py)"]
    n6["export_iteration (backend/app/routers/export.py)"]
    n7["import_iteration (backend/app/routers/export.py)"]
    n8["preview_iteration_import (backend/app/routers/export.py)"]
    n9["write_new_iteration_import (backend/app/routers/export.py)"]
    n10["get_gantt_data (backend/app/routers/gantt.py)"]
    n11["preview_iteration_schedule (backend/app/routers/gantt.py)"]
    n12["schedule_iteration (backend/app/routers/gantt.py)"]
    n1 --> n0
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
    click n0 "../modules/iteration_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/export.md"
    click n7 "../modules/export.md"
    click n8 "../modules/export.md"
    click n9 "../modules/export.md"
    click n10 "../modules/routers_gantt.md"
    click n11 "../modules/routers_gantt.md"
    click n12 "../modules/routers_gantt.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_service](../modules/iteration_service.md) | 29 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_iteration` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_iteration_gantt` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_iteration_plan_readiness` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_iteration_summary` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `list_iterations` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `export_iteration` | call | [export](../modules/export.md) | 1 |
| `import_iteration` | call | [export](../modules/export.md) | 1 |
| `preview_iteration_import` | call | [export](../modules/export.md) | 1 |
| `write_new_iteration_import` | call | [export](../modules/export.md) | 1 |
| `get_gantt_data` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `preview_iteration_schedule` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `schedule_iteration` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |

> References: showing 12 of 102 logical references; 90 omitted by the 12-row generated summary limit.
