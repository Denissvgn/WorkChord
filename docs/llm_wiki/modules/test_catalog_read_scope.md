# test_catalog_read_scope Module

**Path:** `backend/tests/test_catalog_read_scope.py`

## Description

Read scope of the workspace-wide tables and of the model catalog entries.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `SHARED_READ_TABLES`, `WORKSPACE_READ_TABLES`, `Authority`, `AuthorityError`, `_scope_conditions` |
| `app.config` | `get_settings` |
| `app.database` | `Base`, `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.project` | `Project` |
| `app.services.agent_service` | `hash_api_key` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/database.py"]
    n3["backend/app/main.py"]
    n4["backend/app/models/agent.py"]
    n5["backend/app/models/identity.py"]
    n6["backend/app/models/project.py"]
    n7["backend/app/services/agent_service.py"]
    n8["backend/tests/support/both_databases.py"]
    n9["backend/tests/test_catalog_read_scope.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n2
    n4 --> n6
    n5 --> n2
    n6 --> n2
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n4
    n7 --> n5
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/app_database.md"
    click n3 "../modules/app_main.md"
    click n4 "../modules/models_agent.md"
    click n5 "../modules/models_identity.md"
    click n6 "../modules/models_project.md"
    click n7 "../modules/agent_service.md"
    click n8 "../modules/both_databases.md"
    click n9 "../modules/test_catalog_read_scope.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [both_databases](../modules/both_databases.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_entry` | `(key: str) -> AgentModelCatalogEntry` | — | — |
| `test_every_scope_table_name_is_a_mapped_table` | `()` | — | — |
| `test_catalog_entries_have_a_defined_read_condition_without_a_workspace_role` | `(kind)` | `@pytest.mark.parametrize('kind', ['agent', 'human'])` | — |
| `test_project_only_readers_list_and_read_every_catalog_entry` | *(async)* `(db_session_factory, kind)` | `@both_databases`, `@pytest.mark.parametrize('kind', ['agent', 'human'])` | — |
| `test_managed_agent_with_only_a_project_role_lists_the_catalog` | *(async)* `(db_session_factory, monkeypatch)` | `@both_databases` | — |
