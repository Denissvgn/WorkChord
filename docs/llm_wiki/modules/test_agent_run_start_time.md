# test_agent_run_start_time Module

**Path:** `backend/tests/test_agent_run_start_time.py`

## Description

A run's start time comes from the service clock tests control, and the real clock by default.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `command_transaction` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.schemas.agent` | `AgentRunCreate` |
| `app.services` | `agent_service` |
| `app.services.agent_service` | `AgentService` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `httpx` | `httpx` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/schemas/agent.py"]
    n4["backend/app/services/agent_service.py"]
    n5["backend/app/utils/time.py"]
    n6["backend/tests/test_agent_run_start_time.py"]
    n7["backend/tests/test_delivery_scenarios.py"]
    n1 --> n0
    n2 --> n5
    n4 --> n0
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n4
    click n0 "../modules/commands.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/schemas_agent.md"
    click n4 "../modules/agent_service.md"
    click n5 "../modules/time.md"
    click n6 "../modules/test_agent_run_start_time.md"
    click n7 "../modules/test_delivery_scenarios.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [commands](../modules/commands.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_start` | *(async)* `(factory, scenario, scopes = LEGACY_SCOPES)` | — | — |
| `test_a_started_run_takes_its_start_time_from_the_patched_service_clock` | *(async)* `(delivery_store, frozen_clock, monkeypatch)` | — | — |
| `test_a_started_run_without_a_patched_clock_is_stamped_by_the_real_one` | *(async)* `(delivery_store)` | — | — |
| `test_a_legacy_run_start_over_http_is_refused_for_two_different_reasons` | *(async)* `(delivery_store)` | — | Both refusals answer 403, so the status alone does not say which rule applied. |
