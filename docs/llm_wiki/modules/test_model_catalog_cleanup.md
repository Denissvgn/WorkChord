# test_model_catalog_cleanup Module

**Path:** `backend/tests/test_model_catalog_cleanup.py`

## Description

Model cleanup operates on reviewed catalog entries and retains execution evidence.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/tests/migrations/test_model_archive_migration.py"]
    n2["backend/tests/test_agent_deletion.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_managed_authority.py"]
    n5["backend/tests/test_model_binding_cleanup.py"]
    n6["backend/tests/test_model_catalog_cleanup.py"]
    n1 --> n0
    n1 --> n6
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n2 --> n6
    n4 --> n0
    n4 --> n3
    n5 --> n0
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n0
    n6 --> n3
    n6 --> n4
    click n0 "../modules/models_agent.md"
    click n1 "../modules/test_model_archive_migration.md"
    click n2 "../modules/test_agent_deletion.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_managed_authority.md"
    click n5 "../modules/test_model_binding_cleanup.md"
    click n6 "../modules/test_model_catalog_cleanup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_model_archive_migration](../modules/test_model_archive_migration.md) |
| Inbound | [test_agent_deletion](../modules/test_agent_deletion.md) |
| Inbound | [test_model_binding_cleanup](../modules/test_model_binding_cleanup.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `model` | `(key, **overrides)` | — | — |
| `test_catalog_cleanup_rechecks_preview_and_retains_history` | *(async)* `(managed_store)` | — | — |
| `test_cleanup_protects_active_bindings_and_keeps_the_in_use_key` | *(async)* `(managed_store)` | — | — |
