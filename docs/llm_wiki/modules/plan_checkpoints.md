# plan_checkpoints Module

**Path:** `backend/app/services/plan_checkpoints.py`

## Description

The six plan checkpoints people and the PM read, derived once on the server.

The plan page and the PM role skill use these ids, in this order. Each
checkpoint is ``done``, ``warn`` (usable but needs attention), ``todo`` (the
next thing to do), or ``blocked`` (an earlier checkpoint must be done first).

When the selected work calendar does not cover the iteration, the iteration checkpoint returns a warning with the reason calendar_outside_year. Plan can open calendar settings while the other checkpoints retain their own states.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/iteration_service.py"]
    n1["backend/app/services/plan_checkpoints.py"]
    n2["backend/tests/test_plan_checkpoints.py"]
    n3["backend/tests/test_quota_planning.py"]
    n0 --> n1
    n2 --> n1
    n3 --> n0
    n3 --> n1
    click n0 "../modules/iteration_service.md"
    click n1 "../modules/plan_checkpoints.md"
    click n2 "../modules/test_plan_checkpoints.md"
    click n3 "../modules/test_quota_planning.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_service](../modules/iteration_service.md) |
| Inbound | [test_plan_checkpoints](../modules/test_plan_checkpoints.md) |
| Inbound | [test_quota_planning](../modules/test_quota_planning.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `plan_checkpoints` | `(*, team_member_count: int, team_members_no_capacity: int, task_count: int, tasks_without_assignee: int, tasks_without_effort: int, has_schedule: bool, tasks_agent_without_capacity: int = 0, tasks_agent_definition_gaps: int = 0, risk_count: int, calendar_covers_iteration: bool = True, inverted_dependency_count: int = 0, agent_rows_undispatchable: int = 0, supplier_quota_counts: dict[str, int] \| None = None, tasks_waiting_on_owner_approval: int = 0) -> list[dict[str, Any]]` | — | Return the ordered checkpoints for one existing planning period. |
