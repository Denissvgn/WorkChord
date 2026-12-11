# test_model_binding_cleanup Module

**Path:** `backend/tests/test_model_binding_cleanup.py`

## Description

Cleanup keeps resumable routing and historical bindings independently addressable.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentRun` |
| `app.utils.time` | `utc_now` |
| `tests.test_agent_model_catalog_api` | `_command_headers` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_model_catalog_cleanup` | `model` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/utils/time.py"]
    n2["backend/tests/test_agent_model_catalog_api.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_managed_authority.py"]
    n5["backend/tests/test_model_binding_cleanup.py"]
    n6["backend/tests/test_model_catalog_cleanup.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n0
    n6 --> n3
    n6 --> n4
    click n0 "../modules/models_agent.md"
    click n1 "../modules/time.md"
    click n2 "../modules/test_agent_model_catalog_api.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_managed_authority.md"
    click n5 "../modules/test_model_binding_cleanup.md"
    click n6 "../modules/test_model_catalog_cleanup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |
| Outbound | [test_model_catalog_cleanup](../modules/test_model_catalog_cleanup.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_binding_cleanup_rechecks_actor_and_preserves_history` | *(async)* `(managed_store)` | — | — |
