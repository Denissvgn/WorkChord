# test_pm_agent_execution_refusal Module

**Path:** `backend/tests/test_pm_agent_execution_refusal.py`

## Description

A PM agent is never routed execution, rework or recovery work, and may not newly hold work:execute.

## Imports

| Source | Symbols |
|--------|---------|
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.services.agent_routing_policy` | `AssignmentIntent` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/services/agent_routing_policy.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/app/services/agent_work_service.py"]
    n5["backend/tests/test_delivery_scenarios.py"]
    n6["backend/tests/test_managed_authority.py"]
    n7["backend/tests/test_pm_agent_execution_refusal.py"]
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n5
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/app_main.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/agent_routing_policy.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/test_delivery_scenarios.md"
    click n6 "../modules/test_managed_authority.md"
    click n7 "../modules/test_pm_agent_execution_refusal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [agent_routing_policy](../modules/agent_routing_policy.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [agent_work_service](../modules/agent_work_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `operator_client` | `()` | — | — |
| `_unsaved_actor` | `(role, scopes)` | — | — |
| `_actor` | *(async)* `(factory, name, role, scopes)` | — | — |
| `_refused` | `(response)` | — | — |
| `test_an_assignment_of_execution_rework_or_recovery_to_a_pm_is_refused` | `(intent, scopes)` | `@pytest.mark.parametrize('intent', EXECUTION_INTENTS)`, `@pytest.mark.parametrize('scopes', [{'work:execute'}, {'admin'}, {'work:execute', 'recovery:write', 'assignments:write'}])` | — |
| `test_a_pm_may_still_be_assigned_verification` | `()` | — | — |
| `test_creating_a_pm_agent_with_work_execute_is_refused_with_a_next_step` | *(async)* `(managed_store)` | — | — |
| `test_an_update_that_leaves_a_pm_holding_work_execute_is_refused` | *(async)* `(managed_store)` | — | — |
| `test_a_pm_that_already_holds_work_execute_is_reported_until_the_scope_is_removed` | *(async)* `(managed_store)` | — | — |
