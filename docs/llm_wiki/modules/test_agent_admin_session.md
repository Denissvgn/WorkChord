# test_agent_admin_session Module

**Path:** `backend/tests/test_agent_admin_session.py`

## Description

An agent's read-only admin browser session: issued for admin:read only, reads, never writes, never renewed.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `ADMIN_READ_SCOPE` |
| `app.authority` | `AuthorityError` |
| `app.config` | `Settings`, `get_settings` |
| `app.main` | `app` |
| `app.models.identity` | `CommandAudit`, `Principal` |
| `app.models.user_session` | `UserSession` |
| `app.services.identity_service` | `IdentityService`, `digest` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `tests.support.routes` | `api_routes` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_admin_session.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_agent_admin_session.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(cookie = None, **headers)` | — | — |
| `create_agent` | *(async)* `(name, scopes)` | — | — |
| `open_session` | *(async)* `(api_key)` | — | — |
| `csrf_of` | *(async)* `(factory, token)` | — | — |
| `test_an_agent_with_the_scope_obtains_the_session_and_without_it_is_refused` | *(async)* `(managed_store)` | — | — |
| `test_the_session_reads_admin_screens_redacted_and_audited` | *(async)* `(managed_store)` | — | — |
| `test_every_request_but_a_read_and_sign_out_is_refused_on_the_session` | *(async)* `(managed_store, monkeypatch, mode)` | `@pytest.mark.parametrize('mode', ['managed', 'trusted_local'])` | Every route of the app with a method other than GET and HEAD refuses the session before it decides. |
| `test_the_session_cannot_be_renewed_or_combined_with_another_credential` | *(async)* `(managed_store)` | — | — |
| `test_the_session_expires_at_the_configured_lifetime` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_revoking_the_scope_ends_the_session_on_its_next_request` | *(async)* `(managed_store)` | — | — |
| `test_the_full_admin_scope_is_not_carried_into_the_session` | *(async)* `(managed_store)` | — | — |
| `test_the_lifetime_is_short_by_construction` | `()` | — | — |
