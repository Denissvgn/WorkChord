# PMOwnership

**Location:** `backend/app/services/pm_ownership_service.py:25`
**Kind:** Class
**Bases:** —
**Module:** [pm_ownership_service](../modules/pm_ownership_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `PMOwnership` in `backend/app/services/pm_ownership_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `topology_id` | `int` | *required* | — |
| `topology_revision` | `int` | *required* | — |
| `primary_actor_id` | `int \| None` | *required* | — |
| `by_project` | `dict[int, tuple[int \| None, int]]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `owner` | `(project_id: int \| None) -> tuple[int \| None, int]` | — | — |
| `require` | `(actor_id: int, project_id: int \| None) -> None` | — | — |
| `evidence` | `(actor_id: int, project_id: int \| None) -> dict` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMOwnership (backend/app/services/pm_ownership_service.py)"]
    n1["backend/app/authority.py"]
    n2["backend/app/services/agent_team_setup_service.py"]
    n3["project_ownership (backend/app/services/pm_ownership_service.py)"]
    n4["test_an_agent_schedules_only_with_planning_write (backend/tests/test_start_without_dates.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/pm_ownership_service.md"
    click n1 "../modules/app_authority.md"
    click n2 "../modules/agent_team_setup_service.md"
    click n3 "../modules/pm_ownership_service.md"
    click n4 "../modules/test_start_without_dates.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pm_ownership_service](../modules/pm_ownership_service.md) | 3 | `by_project`, `primary_actor_id`, `topology_id`, `topology_revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `authority` | import | [app_authority](../modules/app_authority.md) | — |
| `agent_team_setup_service` | import | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `project_ownership` | call | [pm_ownership_service](../modules/pm_ownership_service.md) | 1 |
| `project_ownership` | type_reference | [pm_ownership_service](../modules/pm_ownership_service.md) | — |
| `test_an_agent_schedules_only_with_planning_write` | call | [test_start_without_dates](../modules/test_start_without_dates.md) | 1 |
