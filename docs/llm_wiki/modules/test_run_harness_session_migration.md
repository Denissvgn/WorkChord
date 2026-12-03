# test_run_harness_session_migration Module

**Path:** `backend/tests/migrations/test_run_harness_session_migration.py`

## Description

Run harness sessions migrate onto existing runs: begin-time sessions stay first and later ones are indexed.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.services.upgrade_service` | `alembic_config` |
| `importlib` | `importlib` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `inspect`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/project.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/services/upgrade_service.py"]
    n4["backend/tests/migrations/test_run_harness_session_migration.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_project.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/upgrade_service.md"
    click n4 "../modules/test_run_harness_session_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_existing_begin_time_sessions_and_review_sessions_survive_and_runs_gain_indexed_sessions` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
