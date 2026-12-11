# test_agent_deletion Module

**Path:** `backend/tests/test_agent_deletion.py`

## Description

_Auto-generated from `backend/tests/test_agent_deletion.py`._

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamManagedObject`, `AgentTeamTopology`, `AgentTeamTopologyMember`, `TaskEvent` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_model_catalog_cleanup` | `model` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/tests/test_agent_deletion.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_managed_authority.py"]
    n5["backend/tests/test_model_catalog_cleanup.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n5 --> n0
    n5 --> n3
    n5 --> n4
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/test_agent_deletion.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_managed_authority.md"
    click n5 "../modules/test_model_catalog_cleanup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |
| Outbound | [test_model_catalog_cleanup](../modules/test_model_catalog_cleanup.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_review_and_delete_one_agent` | *(async)* `(managed_store)` | — | — |
| `test_agent_history_and_profile_are_protected` | *(async)* `(managed_store)` | — | — |
| `test_archive_from_directory_preserves_actor_and_history` | *(async)* `(managed_store, history)` | `@pytest.mark.parametrize('history', ['assignments', 'large_event_history'])` | — |
