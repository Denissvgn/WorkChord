# TaskModelChoiceService

**Location:** `backend/app/services/task_model_choice.py:44`
**Kind:** Class
**Bases:** —
**Module:** [services_task_model_choice](../modules/services_task_model_choice.md)

## Description

_Auto-generated from `TaskModelChoiceService` in `backend/app/services/task_model_choice.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `_authorize` | `()` | — | — |
| `pending` | *(async)* `(after_id = 0, project_id = None)` | — | — |
| `options` | *(async)* `(task_id, *, selection: SetTaskModel \| None = None, after_binding_id = 0)` | — | — |
| `save` | *(async)* `(task_id: int, data: SetTaskModel)` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskModelChoiceService (backend/app/services/task_model_choice.py)"]
    n1["backend/app/mcp_server.py"]
    n2["choose_task_model (backend/app/routers/task_domain.py)"]
    n3["task_model_options (backend/app/routers/task_domain.py)"]
    n4["tasks_needing_model (backend/app/routers/task_domain.py)"]
    n5["test_choice_preserves_exact_pair_without_dispatch_and_rechecks_team (backend/tests/test_task_model_choice.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/services_task_model_choice.md"
    click n1 "../modules/mcp_server.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/test_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_task_model_choice](../modules/services_task_model_choice.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `choose_task_model` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `task_model_options` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `tasks_needing_model` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `test_choice_preserves_exact_pair_without_dispatch_and_rechecks_team` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
