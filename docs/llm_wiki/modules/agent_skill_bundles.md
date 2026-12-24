# agent_skill_bundles Module

**Path:** `backend/app/routers/agent_skill_bundles.py`

## Description

Read-only HTTP delivery for immutable agent role-skill artifacts.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `refuse_person_without_agent_key` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.schemas.agent_skill_bundle` | `SkillBundleCatalogResponse`, `SkillBundleDiscoveryResponse`, `SkillBundleManifestResponse` |
| `app.services.agent_service` | `AgentService`, `actor_has_scope` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService`, `SkillBundleArtifactError`, `SkillBundleNotFoundError`, `SkillBundlePayload` |
| `app.services.identity_service` | `IdentityService` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query`, `Request`, `Response`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Callable`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/database.py"]
    n3["backend/app/main.py"]
    n4["backend/app/routers/__init__.py"]
    n5["backend/app/routers/agent.py"]
    n6["backend/app/routers/agent_skill_bundles.py"]
    n7["backend/app/schemas/agent_skill_bundle.py"]
    n8["backend/app/services/agent_service.py"]
    n9["backend/app/services/agent_skill_bundle_service.py"]
    n10["backend/app/services/identity_service.py"]
    n11["backend/tests/test_agent_route_permission_matrix.py"]
    n0 --> n1
    n0 --> n2
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n4 --> n5
    n4 --> n6
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n8 --> n0
    n8 --> n1
    n9 --> n1
    n9 --> n7
    n10 --> n0
    n10 --> n1
    n11 --> n1
    n11 --> n6
    n11 --> n8
    n11 --> n10
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/app_database.md"
    click n3 "../modules/app_main.md"
    click n4 "../modules/routers___init__.md"
    click n5 "../modules/routers_agent.md"
    click n6 "../modules/agent_skill_bundles.md"
    click n7 "../modules/agent_skill_bundle.md"
    click n8 "../modules/agent_service.md"
    click n9 "../modules/agent_skill_bundle_service.md"
    click n10 "../modules/identity_service.md"
    click n11 "../modules/test_agent_route_permission_matrix.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Inbound | [routers___init__](../modules/routers___init__.md) |
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [test_agent_route_permission_matrix](../modules/test_agent_route_permission_matrix.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [agent_skill_bundle](../modules/agent_skill_bundle.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) |
| Outbound | [identity_service](../modules/identity_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_agent_skill_bundle_service` | *(async)* `() -> AgentSkillBundleService` | — | Create a service against the configured code-owned artifact directory. |
| `require_agent_skill_bundle_access` | *(async)* `(request: Request, db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> None` | — | Require skills:read unless public code-artifact delivery is explicit. |
| `_resolve_payload` | `(action: Callable[[], SkillBundlePayload]) -> SkillBundlePayload` | — | — |
| `_etag_matches` | `(if_none_match: str \| None, etag: str) -> bool` | — | — |
| `_response` | `(payload: SkillBundlePayload, request: Request) -> Response` | — | — |
| `discover_agent_skill_bundles` | *(async)* `(request: Request, service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)], _access: Annotated[None, Depends(require_agent_skill_bundle_access)]) -> Response` | `@well_known_router.get('/.well-known/workchord-agent-skills.json', response_model=SkillBundleDiscoveryResponse)` | Advertise the current catalog URL without embedding instance data. |
| `list_agent_skill_bundles` | *(async)* `(request: Request, service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)], _access: Annotated[None, Depends(require_agent_skill_bundle_access)]) -> Response` | `@router.get('/agent/skill-bundles', response_model=SkillBundleCatalogResponse)` | Serve the byte-exact mutable catalog emitted by the build. |
| `get_agent_skill_bundle_manifest` | *(async)* `(skill_name: str, version: str, request: Request, service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)], _access: Annotated[None, Depends(require_agent_skill_bundle_access)]) -> Response` | `@router.get('/agent/skill-bundles/{skill_name}/{version}/manifest', response_model=SkillBundleManifestResponse)` | Serve one immutable exact-version role manifest. |
| `download_agent_skill_bundle` | *(async)* `(skill_name: str, version: str, request: Request, service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)], _access: Annotated[None, Depends(require_agent_skill_bundle_access)], archive_format: Annotated[Literal['zip', 'tar.gz'], Query(alias='format')] = 'zip') -> Response` | `@router.get('/agent/skill-bundles/{skill_name}/{version}/download', responses={status.HTTP_200_OK: {'content': {'application/zip': {}, 'application/gzip': {}}}})` | Download an immutable zip or tar.gz role archive. |
| `inspect_agent_skill_bundle_file` | *(async)* `(skill_name: str, version: str, file_path: str, request: Request, service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)], _access: Annotated[None, Depends(require_agent_skill_bundle_access)]) -> Response` | `@router.get('/agent/skill-bundles/{skill_name}/{version}/files/{file_path:path}', responses={status.HTTP_200_OK: {'content': {'text/markdown': {}, 'application/yaml': {}, 'application/octet-stream': {}}}})` | Inspect one catalog-allow-listed file from the immutable role archive. |
