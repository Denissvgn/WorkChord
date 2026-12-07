# agent_connect Module

**Path:** `backend/app/routers/agent_connect.py`

## Description

Public, secret-free hint telling an agent how to connect and obtain a key.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.admin_read` | `ADMIN_READ_SCOPE` |
| `app.config` | `get_settings` |
| `app.schemas.agent_connect` | `AgentConnectAdminRead`, `AgentConnectCredential`, `AgentConnectResponse`, `AgentConnectRole` |
| `app.schemas.agent_skill_bundle` | `SkillBundleCatalogResponse` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService`, `SkillBundleArtifactError`, `SkillBundleNotFoundError` |
| `app.services.network_access` | `build_network_access` |
| `fastapi` | `APIRouter`, `Depends` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/admin_read.py"]
    n1["backend/app/config.py"]
    n2["backend/app/main.py"]
    n3["backend/app/routers/agent_connect.py"]
    n4["backend/app/schemas/agent_connect.py"]
    n5["backend/app/schemas/agent_skill_bundle.py"]
    n6["backend/app/services/agent_skill_bundle_service.py"]
    n7["backend/app/services/network_access.py"]
    n8["backend/tests/test_agent_admin_read_mcp.py"]
    n9["backend/tests/test_agent_key_delivery.py"]
    n10["backend/tests/test_network_access.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n6 --> n1
    n6 --> n5
    n7 --> n1
    n8 --> n0
    n8 --> n2
    n8 --> n3
    n9 --> n2
    n9 --> n3
    n9 --> n6
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n6
    n10 --> n7
    click n0 "../modules/admin_read.md"
    click n1 "../modules/config.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/routers_agent_connect.md"
    click n4 "../modules/schemas_agent_connect.md"
    click n5 "../modules/agent_skill_bundle.md"
    click n6 "../modules/agent_skill_bundle_service.md"
    click n7 "../modules/services_network_access.md"
    click n8 "../modules/test_agent_admin_read_mcp.md"
    click n9 "../modules/test_agent_key_delivery.md"
    click n10 "../modules/test_network_access.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Inbound | [test_agent_admin_read_mcp](../modules/test_agent_admin_read_mcp.md) |
| Inbound | [test_agent_key_delivery](../modules/test_agent_key_delivery.md) |
| Inbound | [test_network_access](../modules/test_network_access.md) |
| Outbound | [admin_read](../modules/admin_read.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [schemas_agent_connect](../modules/schemas_agent_connect.md) |
| Outbound | [agent_skill_bundle](../modules/agent_skill_bundle.md) |
| Outbound | [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) |
| Outbound | [services_network_access](../modules/services_network_access.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_agent_connect_bundle_service` | *(async)* `() -> AgentSkillBundleService` | — | Read role scopes from the same deployed catalog the skill routes serve. |
| `_roles` | `(service: AgentSkillBundleService) -> list[AgentConnectRole]` | — | — |
| `get_agent_connect_hint` | *(async)* `(service: Annotated[AgentSkillBundleService, Depends(get_agent_connect_bundle_service)]) -> AgentConnectResponse` | `@router.get('/.well-known/workchord/agent-connect.json', response_model=AgentConnectResponse)` | Tell an unauthenticated agent where to connect and what key it needs. |
