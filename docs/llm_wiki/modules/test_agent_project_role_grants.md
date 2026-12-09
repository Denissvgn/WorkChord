# test_agent_project_role_grants Module

**Path:** `backend/tests/test_agent_project_role_grants.py`

## Description

An agent key changes project roles only for other principals and only within its own role on the project.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceAuthorityState` |
| `app.services.agent_service` | `hash_api_key` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/services/agent_service.py"]
    n5["backend/tests/test_agent_project_role_grants.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_managed_authority.py"]
    n1 --> n0
    n4 --> n0
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n6 --> n1
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n6
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/agent_service.md"
    click n5 "../modules/test_agent_project_role_grants.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(token = None, **headers)` | — | — |
| `add_granter` | *(async)* `(factory, project_id, role, scopes = '["planning:write", "tasks:write"]')` | — | A PM agent with planning:write and the given role on the project (or none); returns its principal ID. |
| `add_agent_principal` | *(async)* `(factory, actor_id)` | — | — |
| `role_of` | *(async)* `(factory, project_id, principal_id)` | — | — |
| `audit_count` | *(async)* `(factory)` | — | — |
| `put_role` | *(async)* `(caller, project_id, principal_id, role)` | — | — |
| `assert_refused` | `(response, code)` | — | — |
| `local_store` | *(async)* `(delivery_store, monkeypatch)` | `@pytest_asyncio.fixture` | — |
| `test_an_agent_never_grants_or_revokes_its_own_project_role` | *(async)* `(local_store, own_role)` | `@pytest.mark.parametrize('own_role', ['manager', 'executor', None])` | — |
| `test_a_manager_agent_grants_and_revokes_the_roles_of_other_agents` | *(async)* `(local_store)` | — | — |
| `test_an_agent_below_manager_grants_only_its_own_role` | *(async)* `(local_store, own_role, allowed)` | `@pytest.mark.parametrize(('own_role', 'allowed'), [('executor', 'executor'), ('reviewer', 'reviewer'), ('editor', 'editor'), ('viewer', 'viewer'), (None, None)])` | — |
| `test_an_agent_cannot_change_or_revoke_a_role_beyond_its_own` | *(async)* `(local_store)` | — | — |
| `test_a_role_on_another_project_admits_nothing` | *(async)* `(local_store)` | — | — |
| `test_operators_and_the_admin_key_grant_any_role_as_before` | *(async)* `(local_store)` | — | — |
| `test_on_a_managed_workspace_a_manager_agent_grants_others_and_people_keep_their_rights` | *(async)* `(managed_store)` | — | — |
