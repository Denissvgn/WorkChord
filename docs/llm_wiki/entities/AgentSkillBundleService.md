# AgentSkillBundleService

**Location:** `backend/app/services/agent_skill_bundle_service.py:121`
**Kind:** Class
**Bases:** —
**Module:** [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md)

## Description

Validate and serve only files emitted by the deterministic skill build.

`catalog()` exposes a defensive typed copy for internal consumers such as team setup, while using the same release validation and cache as HTTP delivery. The returned model can be modified without changing later consumers' package identities.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `_release_cache` | `dict[tuple[Any, ...], _CachedRelease]` | `{}` | — |
| `_cache_metrics` | `Counter[str]` | `Counter()` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(artifact_root: Path \| None = None)` | — | — |
| `cache_metrics` | `() -> dict[str, int]` | `@classmethod` | Return process-local validation/cache counters for health exporters. |
| `clear_cache` | `() -> None` | `@classmethod` | Clear validated snapshots; intended for deterministic test isolation. |
| `_record_cache_event` | `(event: str) -> None` | `@classmethod` | — |
| `_sha256` | `(content: bytes) -> str` | `@staticmethod` | — |
| `_json_bytes` | `(value: dict[str, Any]) -> bytes` | `@staticmethod` | — |
| `_validate_artifact_name` | `(path: str) -> str` | `@staticmethod` | — |
| `_validate_skill_file_path` | `(path: str) -> str` | `@staticmethod` | — |
| `_read_artifact` | `(filename: str, *, max_bytes: int) -> bytes` | — | — |
| `_release_identity` | `() -> tuple[Any, ...]` | — | Fingerprint release metadata and bounded root entry identities. |
| `_archive_store_identity` | `() -> tuple[Any, ...] \| None` | — | Include retained immutable release entries in validated-cache identity. |
| `_index_unique_records` | `(records: list[Any], *, label: str) -> dict[str, Any]` | `@staticmethod` | — |
| `_validate_skill_entry` | `(skill: SkillBundleCatalogEntry) -> None` | — | — |
| `_validate_release` | `(*, require_trusted_pin: bool = True) -> _LoadedRelease` | — | — |
| `_with_retained_releases` | `(current: _LoadedRelease) -> _LoadedRelease` | — | Add exact historical packages from complete, independently verified releases. |
| `_load_release` | `() -> _LoadedRelease` | — | Return one atomically validated snapshot shared by REST and MCP callers. |
| `_find_skill` | `(release: _LoadedRelease, skill_name: str, version: str) -> SkillBundleCatalogEntry` | `@staticmethod` | — |
| `_find_archive` | `(skill: SkillBundleCatalogEntry, archive_format: Literal['zip', 'tar.gz']) -> SkillBundleArchiveRecord` | `@staticmethod` | — |
| `catalog` | `() -> SkillBundleCatalogResponse` | — | Return current and retained entries for exact-pin setup validation. |
| `catalog_payload` | `() -> SkillBundlePayload` | — | Return the byte-exact mutable catalog build artifact. |
| `discovery_payload` | `(catalog_url: str) -> SkillBundlePayload` | — | Return the well-known pointer plus current catalog identity. |
| `manifest_payload` | `(skill_name: str, version: str) -> SkillBundlePayload` | — | Return a role-local manifest whose bytes cannot drift with other roles. |
| `archive_payload` | `(skill_name: str, version: str, archive_format: Literal['zip', 'tar.gz']) -> SkillBundlePayload` | — | Return one immutable archive after release-wide checksum validation. |
| `file_payload` | `(skill_name: str, version: str, requested_path: str) -> SkillBundlePayload` | — | Inspect one allow-listed file directly from the validated zip artifact. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentSkillBundleService (backend/app/services/agent_skill_bundle_service.py)"]
    n1["_agent_skill_bundle_service (backend/app/mcp_agent_tools.py)"]
    n2["get_agent_capabilities (backend/app/routers/agent.py)"]
    n3["_roles (backend/app/routers/agent_connect.py)"]
    n4["get_agent_connect_bundle_service (backend/app/routers/agent_connect.py)"]
    n5["get_agent_connect_hint (backend/app/routers/agent_connect.py)"]
    n6["discover_agent_skill_bundles (backend/app/routers/agent_skill_bundles.py)"]
    n7["download_agent_skill_bundle (backend/app/routers/agent_skill_bundles.py)"]
    n8["get_agent_skill_bundle_manifest (backend/app/routers/agent_skill_bundles.py)"]
    n9["get_agent_skill_bundle_service (backend/app/routers/agent_skill_bundles.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/agent_skill_bundle_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent_connect.md"
    click n4 "../modules/routers_agent_connect.md"
    click n5 "../modules/routers_agent_connect.md"
    click n6 "../modules/agent_skill_bundles.md"
    click n7 "../modules/agent_skill_bundles.md"
    click n8 "../modules/agent_skill_bundles.md"
    click n9 "../modules/agent_skill_bundles.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) | 24 | `_cache_metrics`, `_release_cache` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_agent_skill_bundle_service` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `_agent_skill_bundle_service` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `get_agent_capabilities` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `_roles` | type_reference | [routers_agent_connect](../modules/routers_agent_connect.md) | — |
| `get_agent_connect_bundle_service` | call | [routers_agent_connect](../modules/routers_agent_connect.md) | 1 |
| `get_agent_connect_bundle_service` | type_reference | [routers_agent_connect](../modules/routers_agent_connect.md) | — |
| `get_agent_connect_hint` | type_reference | [routers_agent_connect](../modules/routers_agent_connect.md) | — |
| `discover_agent_skill_bundles` | type_reference | [agent_skill_bundles](../modules/agent_skill_bundles.md) | — |
| `download_agent_skill_bundle` | type_reference | [agent_skill_bundles](../modules/agent_skill_bundles.md) | — |
| `get_agent_skill_bundle_manifest` | type_reference | [agent_skill_bundles](../modules/agent_skill_bundles.md) | — |
| `get_agent_skill_bundle_service` | call | [agent_skill_bundles](../modules/agent_skill_bundles.md) | 1 |
| `get_agent_skill_bundle_service` | type_reference | [agent_skill_bundles](../modules/agent_skill_bundles.md) | — |

> References: showing 12 of 38 logical references; 26 omitted by the 12-row generated summary limit.
