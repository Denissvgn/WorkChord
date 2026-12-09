# test_pm_agent_reopen Module

**Path:** `backend/tests/test_pm_agent_reopen.py`

## Description

A PM agent reopens closed work with the reopen command, which checks manage; nothing else loosens.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `internal_authority` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.delivery_dependency_service` | `reopen_step` |
| `httpx` | `httpx` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/main.py"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/models/project.py"]
    n6["backend/app/models/task.py"]
    n7["backend/app/services/agent_service.py"]
    n8["backend/app/services/delivery_dependency_service.py"]
    n9["backend/tests/test_delivery_scenarios.py"]
    n10["backend/tests/test_managed_authority.py"]
    n11["backend/tests/test_pm_agent_reopen.py"]
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n3
    n2 --> n7
    n3 --> n5
    n3 --> n6
    n5 --> n3
    n5 --> n6
    n6 --> n3
    n6 --> n5
    n7 --> n0
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n7 --> n8
    n8 --> n0
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n9 --> n1
    n9 --> n6
    n9 --> n7
    n10 --> n0
    n10 --> n1
    n10 --> n3
    n10 --> n4
    n10 --> n5
    n10 --> n6
    n10 --> n9
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n9
    n11 --> n10
    click n0 "../modules/app_authority.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/models_project.md"
    click n6 "../modules/models_task.md"
    click n7 "../modules/agent_service.md"
    click n8 "../modules/delivery_dependency_service.md"
    click n9 "../modules/test_delivery_scenarios.md"
    click n10 "../modules/test_managed_authority.md"
    click n11 "../modules/test_pm_agent_reopen.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(**headers)` | — | — |
| `add_agent` | *(async)* `(factory, *, scopes, role = None, project_id = None, agent_role = 'pm')` | — | — |
| `closed_task` | *(async)* `(factory, scenario)` | — | The scenario's closed leaf, recorded as accepted at its current version. |
| `reopen_body` | `(version)` | — | — |
| `task_state` | *(async)* `(factory, task_id)` | — | — |
| `test_a_pm_agent_reopens_a_closed_task_over_rest` | *(async)* `(managed_store)` | — | — |
| `test_a_pm_agent_reopens_a_closed_task_over_mcp` | *(async)* `(managed_store)` | — | — |
| `test_agents_without_manage_are_refused_reopen` | *(async)* `(managed_store, scopes, role, agent_role)` | `@pytest.mark.parametrize(('scopes', 'role', 'agent_role'), [(PM_SCOPES, 'executor', 'pm'), (PM_SCOPES, 'editor', 'pm'), (['planning:read', 'tasks:read', 'tasks:write'], 'manager', 'pm'), (['tasks:read', 'tasks:write', 'work:execute'], 'executor', 'worker'), (PM_SCOPES, None, 'pm')])` | — |
| `test_a_pm_agent_in_another_project_cannot_reopen` | *(async)* `(managed_store)` | — | — |
| `test_the_status_route_still_moves_no_closed_task_and_activation_still_needs_execute` | *(async)* `(managed_store)` | — | — |
| `test_the_reopen_hold_names_the_pm_agent_and_no_execution_scope` | `()` | — | — |
