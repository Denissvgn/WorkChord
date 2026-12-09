# test_scheduling_rules_storage Module

**Path:** `backend/tests/test_scheduling_rules_storage.py`

## Description

Scheduling rules are stored in the database; the checked-in file stays read-only defaults.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.system_settings` | `SystemSetting` |
| `app.services.agent_planning_service` | `AgentPlanningService` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.scheduling_rules_service` | `SCHEDULING_RULES_SETTING_KEY`, `SchedulingRulesService` |
| `hashlib` | `hashlib` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/config.py"]
    n2["backend/app/models/identity.py"]
    n3["backend/app/models/system_settings.py"]
    n4["backend/app/services/agent_planning_service.py"]
    n5["backend/app/services/scheduler_service.py"]
    n6["backend/app/services/scheduling_rules_service.py"]
    n7["backend/tests/test_delivery_scenarios.py"]
    n8["backend/tests/test_managed_authority.py"]
    n9["backend/tests/test_scheduling_rules_storage.py"]
    n4 --> n0
    n4 --> n5
    n5 --> n0
    n5 --> n6
    n6 --> n0
    n6 --> n3
    n7 --> n0
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n7
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    click n0 "../modules/commands.md"
    click n1 "../modules/config.md"
    click n2 "../modules/models_identity.md"
    click n3 "../modules/models_system_settings.md"
    click n4 "../modules/agent_planning_service.md"
    click n5 "../modules/scheduler_service.md"
    click n6 "../modules/scheduling_rules_service.md"
    click n7 "../modules/test_delivery_scenarios.md"
    click n8 "../modules/test_managed_authority.md"
    click n9 "../modules/test_scheduling_rules_storage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [commands](../modules/commands.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_system_settings](../modules/models_system_settings.md) |
| Outbound | [agent_planning_service](../modules/agent_planning_service.md) |
| Outbound | [scheduler_service](../modules/scheduler_service.md) |
| Outbound | [scheduling_rules_service](../modules/scheduling_rules_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `digest` | `() -> str` | — | — |
| `operator` | *(async)* `(factory, monkeypatch)` | — | — |
| `fresh_service` | `()` | `@pytest.fixture(autouse=True)` | — |
| `test_save_leaves_the_file_alone_survives_restart_and_reset_returns_defaults` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_invalid_rules_are_refused_and_nothing_is_stored` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_two_workers_see_the_same_rules_after_a_write_and_after_a_reset` | *(async)* `(delivery_store)` | — | — |
| `test_a_stored_override_that_cannot_be_used_is_reported` | *(async)* `(delivery_store)` | — | — |
| `another_worker_stores_one_pass` | *(async)* `(factory)` | — | — |
| `test_scheduling_uses_the_rules_another_worker_stored` | *(async)* `(delivery_store)` | — | — |
| `test_the_planning_snapshot_uses_the_rules_another_worker_stored` | *(async)* `(delivery_store)` | — | — |
