# test_session_limit_dispatch Module

**Path:** `backend/tests/test_session_limit_dispatch.py`

## Description

A dispatcher starts nothing for an agent whose session limit has only been ended by the clock.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentRun` |
| `app.services` | `supplier_capacity_service` |
| `datetime` | `timedelta` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_iteration_dispatch` | `delivery_store`, `dispatch_fixture`, `frozen_working_day` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/services/supplier_capacity_service.py"]
    n2["backend/tests/test_iteration_dispatch.py"]
    n3["backend/tests/test_session_limit_dispatch.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/models_agent.md"
    click n1 "../modules/supplier_capacity_service.md"
    click n2 "../modules/test_iteration_dispatch.md"
    click n3 "../modules/test_session_limit_dispatch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [supplier_capacity_service](../modules/supplier_capacity_service.md) |
| Outbound | [test_iteration_dispatch](../modules/test_iteration_dispatch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `tmp_path` | `(tmp_path_factory)` | `@pytest.fixture` | A plain directory: the profiles of the fixture name it without quoting. A dispatch writes no task journal. |
| `test_a_dispatcher_begins_nothing_after_the_limit` | *(async)* `(dispatch_fixture)` | — | — |
