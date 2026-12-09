# test_runtime_boundaries Module

**Path:** `backend/tests/test_runtime_boundaries.py`

## Description

DBM-PERF-002 and DBM-MAINT-001 runtime-boundary tests.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `authority`, `mcp_server`, `authority`, `mcp_server` |
| `app.admin_read` | `ADMIN_READ_SCOPE` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.maintenance` | `MaintenanceModeError`, `RuntimeBoundaryMiddleware`, `enforce_mcp_access`, `scope_requirement_is_mutating` |
| `app.models.agent` | `AgentActor` |
| `app.models.user_session` | `UserSession` |
| `app.services.agent_service` | `AgentService`, `hash_api_key` |
| `app.services.email_settings_service` | `EmailSettings` |
| `app.services.notification_service` | `NotificationService` |
| `app.services.session_service` | `_token_digest`, `get_or_create_session` |
| `ast` | `ast` |
| `datetime` | `UTC`, `datetime`, `timedelta` |
| `fastapi` | `FastAPI` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `tests.support.routes` | `api_mutation_operations` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_runtime_boundaries.py"]
    n1 --> n0
    click n1 "../modules/test_runtime_boundaries.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ScalarResult](../entities/ScalarResult.md) | 37 | — | — |
| [SessionDouble](../entities/SessionDouble.md) | 45 | — | — |
| [ProviderSessionDouble](../entities/ProviderSessionDouble.md) | 440 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clear_runtime_settings_cache` | `() -> Any` | `@pytest.fixture(autouse=True)` | — |
| `_configure_mode` | `(monkeypatch: pytest.MonkeyPatch, mode: str) -> None` | — | — |
| `_asgi_request` | *(async)* `(app: Any, method: str, path: str) -> tuple[int, dict[str, str], bytes]` | — | — |
| `_boundary_app` | `() -> FastAPI` | — | — |
| `test_validation_only_is_exact_allowlist_and_fail_closed` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
| `test_read_only_maintenance_allows_reads_but_rejects_every_new_write` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
| `test_mcp_scope_contract_fences_mutations_and_preserves_read_tools` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_application_has_one_fail_closed_boundary_for_all_rest_mutations` | `() -> None` | — | — |
| `test_every_mcp_tool_uses_scope_classification_and_mutators_are_write_only` | `() -> None` | — | — |
| `test_every_write_annotated_mcp_tool_requires_a_mutating_scope` | `() -> None` | — | — |
| `test_active_browser_reads_skip_session_commits` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
| `test_validation_session_resolution_has_no_hidden_touch` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
| `test_validation_agent_authentication_has_no_hidden_last_seen_write` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
| `test_smtp_provider_wait_starts_after_database_release` | *(async)* `(monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
