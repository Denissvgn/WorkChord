# test_discovery_routes Module

**Path:** `backend/tests/test_discovery_routes.py`

## Description

Both well-known discovery documents answer in managed mode with their documented access rules.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService` |
| `collections.abc` | `AsyncIterator` |
| `httpx` | `httpx` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `shutil` | `shutil` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/services/agent_service.py"]
    n6["backend/app/services/agent_skill_bundle_service.py"]
    n7["backend/tests/test_discovery_routes.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n1
    n4 --> n1
    n5 --> n0
    n5 --> n3
    n5 --> n4
    n6 --> n0
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/config.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/agent_service.md"
    click n6 "../modules/agent_skill_bundle_service.md"
    click n7 "../modules/test_discovery_routes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `managed_client` | *(async)* `(db_session: AsyncSession, tmp_path: Path, agent_skill_artifact_root: Path, monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[httpx.AsyncClient]` | `@pytest_asyncio.fixture` | — |
| `test_agent_connect_document_is_public_json` | *(async)* `(managed_client: httpx.AsyncClient) -> None` | — | — |
| `test_skill_discovery_serves_an_authorized_reader` | *(async)* `(managed_client: httpx.AsyncClient) -> None` | — | — |
| `test_skill_discovery_keeps_its_normal_access_decisions` | *(async)* `(managed_client: httpx.AsyncClient) -> None` | — | — |
| `test_skill_discovery_refuses_an_actor_whose_identity_is_disabled` | *(async)* `(managed_client: httpx.AsyncClient) -> None` | — | — |
