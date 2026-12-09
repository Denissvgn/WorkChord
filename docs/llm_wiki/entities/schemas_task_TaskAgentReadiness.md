# TaskAgentReadiness

**Location:** `backend/app/schemas/task.py:199`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

Computed advisory readiness for agent execution.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `is_ready` | `bool` | `is_ready` | No | No | `False` | — | — | — |
| `definition_ready` | `bool` | `definition_ready` | No | No | `False` | — | — | — |
| `start_ready` | `bool` | `start_ready` | No | No | `False` | — | — | — |
| `stage` | `Optional[Literal['planned', 'active', 'in_review', 'waiting_on_merge', 'done', 'postponed', 'canceled']]` | `stage` | No | Yes | `None` | — | — | Where the work is: planned, active, in_review (resolved), waiting_on_merge (accepted, only its delivery merge is missing), done (closed), postponed or canceled. Only planned work is judged on start rules; other stages name themselves and add no start blocker. |
| `stage_reason` | `Optional[str]` | `stage_reason` | No | Yes | `None` | — | — | One sentence naming the stage. |
| `blocker_codes` | `list[str]` | `blocker_codes` | No | No | factory: `list` | — | — | — |
| `blockers` | `list[str]` | `blockers` | No | No | factory: `list` | — | — | — |
| `warnings` | `list[str]` | `warnings` | No | No | factory: `list` | — | — | — |
| `criteria` | `list[TaskAgentReadinessCriterion]` | `criteria` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskAgentReadiness (backend/app/schemas/task.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/__init__.py"]
    n3["_add_criterion (backend/app/services/agent_readiness.py)"]
    n4["evaluate_agent_readiness (backend/app/services/agent_readiness.py)"]
    n5["TaskDetailService.detail (backend/app/services/task_detail_service.py)"]
    n6["test_accepted_work_waiting_on_its_merge_reads_as_waiting_on_merge (backend/tests/test_readiness_stage.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_task.md"
    click n2 "../modules/schemas___init__.md"
    click n3 "../modules/agent_readiness.md"
    click n4 "../modules/agent_readiness.md"
    click n5 "../modules/task_detail_service.md"
    click n6 "../modules/test_readiness_stage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task](../modules/schemas_task.md) | 0 | `blocker_codes`, `blockers`, `criteria`, `definition_ready`, `is_ready`, `stage`, `stage_reason`, `start_ready`, `warnings` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `_add_criterion` | type_reference | [agent_readiness](../modules/agent_readiness.md) | — |
| `evaluate_agent_readiness` | call | [agent_readiness](../modules/agent_readiness.md) | 1 |
| `evaluate_agent_readiness` | type_reference | [agent_readiness](../modules/agent_readiness.md) | — |
| `TaskDetailService.detail` | call | [task_detail_service](../modules/task_detail_service.md) | 1 |
| `test_accepted_work_waiting_on_its_merge_reads_as_waiting_on_merge` | call | [test_readiness_stage](../modules/test_readiness_stage.md) | 2 |
