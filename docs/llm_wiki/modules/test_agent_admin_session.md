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
| `tests.test_agent_admin_read` | `api_routes` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/admin_read.py"]
    n1["backend/app/authority.py"]
    n2["backend/app/config.py"]
    n3["backend/app/main.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/models/user_session.py"]
    n6["backend/app/services/identity_service.py"]
    n7["backend/app/utils/time.py"]
    n8["backend/tests/test_agent_admin_read.py"]
    n9["backend/tests/test_agent_admin_session.py"]
    n10["backend/tests/test_delivery_scenarios.py"]
    n11["backend/tests/test_managed_authority.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n1 --> n2
    n1 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n7
    n5 --> n4
    n5 --> n7
    n6 --> n1
    n6 --> n2
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n10
    n8 --> n11
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n9 --> n11
    n10 --> n3
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n10
    click n0 "../modules/admin_read.md"
    click n1 "../modules/authority.md"
    click n2 "../modules/config.md"
    click n3 "../modules/app_main.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/user_session.md"
    click n6 "../modules/identity_service.md"
    click n7 "../modules/time.md"
    click n8 "../modules/test_agent_admin_read.md"
    click n9 "../modules/test_agent_admin_session.md"
    click n10 "../modules/test_delivery_scenarios.md"
    click n11 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [admin_read](../modules/admin_read.md) |
| Outbound | [authority](../modules/authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [user_session](../modules/user_session.md) |
| Outbound | [identity_service](../modules/identity_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_agent_admin_read](../modules/test_agent_admin_read.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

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
