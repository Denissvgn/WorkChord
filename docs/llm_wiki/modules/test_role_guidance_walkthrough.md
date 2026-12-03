# test_role_guidance_walkthrough Module

**Path:** `backend/tests/test_role_guidance_walkthrough.py`

## Description

A PM that sends only the calls the PM role guidance names gets past the two refusals it describes.

Each step below is a route, field or code the guidance spells out; nothing reads server code or the
database to find the next step, except the one place the guidance tells a person to change an allocation.

## Imports

| Source | Symbols |
|--------|---------|
| `app.main` | `app` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.schemas.task` | `TaskCreate` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date` |
| `httpx` | `httpx` |
| `pathlib` | `Path` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/models/task.py"]
    n2["backend/app/schemas/task.py"]
    n3["backend/app/services/delivery_dependency_service.py"]
    n4["backend/app/services/task_service.py"]
    n5["backend/app/utils/time.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_role_guidance_walkthrough.py"]
    n1 --> n5
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/app_main.md"
    click n1 "../modules/models_task.md"
    click n2 "../modules/schemas_task.md"
    click n3 "../modules/delivery_dependency_service.md"
    click n4 "../modules/task_service.md"
    click n5 "../modules/time.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_role_guidance_walkthrough.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |
| Outbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Outbound | [task_service](../modules/task_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_client` | `()` | — | — |
| `_closed_prerequisite_chain` | *(async)* `(factory, scenario)` | — | A closed prerequisite whose acceptance does not match its version, and a task two links behind it. |
| `test_a_pm_reopens_the_closed_prerequisite_whose_acceptance_is_stale` | *(async)* `(delivery_store)` | — | — |
| `test_a_pm_reads_the_shared_capacity_refusal_for_an_undated_task_and_clears_it` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_the_guidance_states_the_walked_steps_in_the_roles_that_own_them` | *(async)* `()` | — | — |
