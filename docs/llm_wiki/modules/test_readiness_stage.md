# test_readiness_stage Module

**Path:** `backend/tests/test_readiness_stage.py`

## Description

Readiness names the stage of work that is past planning, and keeps the start rules for planned work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task` |
| `app.schemas.task` | `TaskAgentReadiness` |
| `app.services.accepted_prerequisites` | `annotate` |
| `app.services.agent_readiness` | `evaluate_agent_readiness` |
| `app.utils.time` | `utc_now` |
| `pytest` | `pytest` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/schemas/task.py"]
    n2["backend/app/services/accepted_prerequisites.py"]
    n3["backend/app/services/agent_readiness.py"]
    n4["backend/app/utils/time.py"]
    n5["backend/tests/test_readiness_stage.py"]
    n0 --> n4
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/models_task.md"
    click n1 "../modules/schemas_task.md"
    click n2 "../modules/accepted_prerequisites.md"
    click n3 "../modules/agent_readiness.md"
    click n4 "../modules/time.md"
    click n5 "../modules/test_readiness_stage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |
| Outbound | [accepted_prerequisites](../modules/accepted_prerequisites.md) |
| Outbound | [agent_readiness](../modules/agent_readiness.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_readiness` | `(**fields)` | — | — |
| `test_work_past_planning_reads_as_its_stage_without_a_start_blocker` | `(status, stage)` | `@pytest.mark.parametrize(('status', 'stage'), [('active', 'active'), ('resolved', 'in_review'), ('closed', 'done')])` | — |
| `test_canceled_work_reads_as_canceled_without_a_start_blocker` | `()` | — | — |
| `test_planned_work_keeps_the_start_criteria` | `()` | — | — |
| `test_postponed_work_keeps_its_blocker` | `()` | — | — |
| `test_accepted_work_waiting_on_its_merge_reads_as_waiting_on_merge` | *(async)* `(monkeypatch)` | — | — |
