# test_schedule_preview_allocation Module

**Path:** `backend/tests/test_schedule_preview_allocation.py`

## Description

A schedule preview reports the allocation refusal the apply would give.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `command_transaction` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.task` | `Task` |
| `app.services` | `work_metrics` |
| `datetime` | `date`, `datetime`, `timezone` |
| `fastapi` | `Request` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_scheduler_dependencies` | `make_plan` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/models/task.py"]
    n4["backend/app/services/work_metrics.py"]
    n5["backend/tests/test_schedule_preview_allocation.py"]
    n6["backend/tests/test_scheduler_dependencies.py"]
    n0 --> n3
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n1
    n4 --> n0
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n3
    n6 --> n4
    click n0 "../modules/commands.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/models_task.md"
    click n4 "../modules/services_work_metrics.md"
    click n5 "../modules/test_schedule_preview_allocation.md"
    click n6 "../modules/test_scheduler_dependencies.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [commands](../modules/commands.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [services_work_metrics](../modules/services_work_metrics.md) |
| Outbound | [test_scheduler_dependencies](../modules/test_scheduler_dependencies.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixed_working_date` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `preview_and_apply` | *(async)* `(db_session_factory, iteration_id)` | — | — |
| `outside_issues` | `(body)` | — | — |
| `test_preview_names_the_tasks_the_apply_refuses` | *(async)* `(db_session_factory)` | — | — |
| `test_preview_of_a_plan_that_fits_reports_nothing_and_the_apply_succeeds` | *(async)* `(db_session_factory)` | — | — |
