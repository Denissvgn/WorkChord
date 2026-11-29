# agent_skill_bundle_service Module

**Path:** `backend/app/services/agent_skill_bundle_service.py`

## Description

Read-only delivery of deterministic agent role-skill build artifacts.

The typed `catalog()` accessor gives team setup a defensive copy of the same validated release used by delivery payloads. Both interfaces retain deployment path resolution, release integrity checks, cache invalidation and configured trust-pin enforcement; caller mutations cannot alter the shared cached catalog.

When `WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR` is configured, the service loads complete retained releases alongside the current release and serves historical packages only by exact name and version. Each retained release is validated independently; damaged or conflicting historical pins fail closed, while unrelated valid entries remain available. The cache identity includes the archive store so changes invalidate the validated snapshot.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.schemas.agent_skill_bundle` | `SkillBundleArchiveRecord`, `SkillBundleCatalogEntry`, `SkillBundleCatalogResponse`, `SkillBundleDiscoveryResponse`, `SkillBundleManifestResponse`, `SkillBundleReleaseIndex` |
| `base64` | `base64` |
| `collections` | `Counter` |
| `dataclasses` | `dataclass` |
| `hashlib` | `hashlib` |
| `io` | `BytesIO` |
| `json` | `json` |
| `logging` | `logging` |
| `os` | `os` |
| `pathlib` | `Path`, `PurePosixPath` |
| `pydantic` | `ValidationError` |
| `re` | `re` |
| `stat` | `stat` |
| `threading` | `threading` |
| `typing` | `Any`, `Literal` |
| `zipfile` | `zipfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/routers/agent.py"]
    n3["backend/app/routers/agent_connect.py"]
    n4["backend/app/routers/agent_skill_bundles.py"]
    n5["backend/app/schemas/agent_skill_bundle.py"]
    n6["backend/app/services/agent_skill_bundle_service.py"]
    n7["backend/app/services/agent_team_setup_service.py"]
    n8["backend/tests/conftest.py"]
    n9["backend/tests/test_agent_key_delivery.py"]
    n10["backend/tests/test_agent_routing_rollout.py"]
    n11["backend/tests/test_agent_team_catalog.py"]
    n1 --> n0
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n0
    n3 --> n5
    n3 --> n6
    n4 --> n0
    n4 --> n5
    n4 --> n6
    n6 --> n0
    n6 --> n5
    n7 --> n0
    n7 --> n5
    n7 --> n6
    n8 --> n0
    n8 --> n6
    n9 --> n3
    n9 --> n6
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n6
    n11 --> n0
    n11 --> n5
    n11 --> n6
    n11 --> n7
    click n0 "../modules/config.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent_connect.md"
    click n4 "../modules/agent_skill_bundles.md"
    click n5 "../modules/agent_skill_bundle.md"
    click n6 "../modules/agent_skill_bundle_service.md"
    click n7 "../modules/agent_team_setup_service.md"
    click n8 "../modules/conftest.md"
    click n9 "../modules/test_agent_key_delivery.md"
    click n10 "../modules/test_agent_routing_rollout.md"
    click n11 "../modules/test_agent_team_catalog.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [routers_agent_connect](../modules/routers_agent_connect.md) |
| Inbound | [agent_skill_bundles](../modules/agent_skill_bundles.md) |
| Inbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Inbound | [conftest](../modules/conftest.md) |
| Inbound | [test_agent_key_delivery](../modules/test_agent_key_delivery.md) |
| Inbound | [test_agent_routing_rollout](../modules/test_agent_routing_rollout.md) |
| Inbound | [test_agent_team_catalog](../modules/test_agent_team_catalog.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [agent_skill_bundle](../modules/agent_skill_bundle.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SkillBundleNotFoundError](../entities/SkillBundleNotFoundError.md) | 40 | `LookupError` | Raised when a requested exact skill, version, format, or file is absent. |
| [SkillBundleArtifactError](../entities/SkillBundleArtifactError.md) | 44 | `RuntimeError` | Raised when deployed build artifacts fail their integrity contract. |
| [SkillBundlePayload](../entities/SkillBundlePayload.md) | 49 | — | Exact response bytes and their transport integrity metadata. |
| [_LoadedRelease](../entities/LoadedRelease.md) | 81 | — | — |
| [_ReleaseLimits](../entities/ReleaseLimits.md) | 90 | — | — |
| [_CachedRelease](../entities/CachedRelease.md) | 99 | — | — |
| [AgentSkillBundleService](../entities/AgentSkillBundleService.md) | 121 | — | Validate and serve only files emitted by the deterministic skill build. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `default_skill_bundle_artifact_root` | `() -> Path` | — | Resolve the deployed artifact directory without reading application data. |
| `default_skill_bundle_archive_store_root` | `() -> Path \| None` | — | Resolve the optional host-managed store of complete immutable releases. |
