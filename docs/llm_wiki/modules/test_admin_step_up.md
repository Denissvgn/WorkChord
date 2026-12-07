# test_admin_step_up Module

**Path:** `backend/tests/test_admin_step_up.py`

## Description

Sensitive admin writes need a short elevation; a trusted-local browser needs a local admin code.

A signed-in admin elevates with a fresh re-authentication at the identity
provider; a trusted-local browser with a single-use code minted on the server
machine. Elevation lasts a fixed time and ends on sign-out, expiry and loss of
the admin role. The admin key is never asked.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `local_admin_code` |
| `app.cli.local_admin_code` | `issue` |
| `app.config` | `get_settings`, `Settings` |
| `app.http_authority` | `STEP_UP_ROUTES`, `needs_step_up` |
| `app.main` | `app` |
| `app.models.identity` | `CommandAudit`, `LocalAdminCode`, `Principal`, `WorkspaceAuthorityState`, `WorkspaceMembership` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.services` | `admin_elevation`, `identity_service` |
| `app.services.identity_service` | `digest` |
| `app.utils.time` | `utc_now` |
| `cryptography.hazmat.primitives.asymmetric` | `rsa` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `jwt` | `jwt` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `types` | `SimpleNamespace` |
| `urllib.parse` | `parse_qs`, `unquote`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_admin_step_up.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_admin_step_up.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(token = None, csrf = None, **headers)` | — | — |
| `key_client` | `()` | — | — |
| `clock` | `(monkeypatch)` | `@pytest.fixture` | The elevation clock, moved by the test. |
| `set_role` | *(async)* `(factory, principal_id, role)` | — | — |
| `session_of` | *(async)* `(factory, token)` | — | — |
| `audits` | *(async)* `(factory, *actions)` | — | — |
| `concrete` | `(path)` | — | — |
| `sensitive_writes` | `()` | — | — |
| `step_up_refused` | `(response)` | — | — |
| `test_every_sensitive_write_names_a_real_route_and_matches_only_it` | `()` | — | — |
| `provider` | `(managed_store, monkeypatch)` | `@pytest.fixture` | An OIDC provider that signs the person in again; the test sets the subject and auth_time. |
| `start_elevation` | *(async)* `(browser, provider, return_to = '/settings?tab=access')` | — | — |
| `finish_elevation` | *(async)* `(browser, attempt)` | — | Complete an attempt in the browser that started it, which may have started others since. |
| `elevate` | *(async)* `(browser, provider)` | — | — |
| `test_sensitive_writes_need_a_fresh_sign_in_that_lasts_a_fixed_time` | *(async)* `(managed_store, provider, clock)` | — | — |
| `test_a_non_admin_is_refused_as_before_not_asked_to_elevate` | *(async)* `(managed_store)` | — | — |
| `test_a_failed_re_authentication_does_not_elevate_and_is_recorded` | *(async)* `(managed_store, provider, case)` | `@pytest.mark.parametrize('case', ['no_auth_time', 'other_person', 'stale_sign_in'])` | — |
| `test_repeated_failures_are_rate_limited_until_the_window_passes` | *(async)* `(managed_store, provider, clock)` | — | — |
| `test_elevation_ends_on_sign_out` | *(async)* `(managed_store, provider)` | — | — |
| `test_elevation_ends_when_the_admin_role_is_revoked` | *(async)* `(managed_store, provider)` | — | — |
| `test_the_admin_key_is_never_asked_to_elevate` | *(async)* `(managed_store)` | — | — |
| `test_switching_step_up_off_leaves_admin_only` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_the_step_up_lifetime_is_bounded` | `(monkeypatch)` | — | — |
| `local_store` | *(async)* `(delivery_store, monkeypatch)` | `@pytest.fixture` | A trusted-local workspace with one browser session and the admin key configured. |
| `mint` | *(async)* `(factory)` | — | — |
| `test_a_trusted_local_browser_is_not_admin_before_a_local_code` | *(async)* `(local_store, clock)` | — | — |
| `test_minting_a_code_removes_used_and_expired_codes` | *(async)* `(local_store, clock)` | — | — |
| `test_wrong_codes_from_many_sessions_hit_a_workspace_limit` | *(async)* `(local_store, clock, monkeypatch)` | — | — |
| `test_a_non_ascii_csrf_token_or_key_is_an_ordinary_refusal` | *(async)* `(managed_store)` | — | — |
| `test_a_non_ascii_csrf_token_from_a_local_admin_is_an_ordinary_refusal` | *(async)* `(local_store)` | — | — |
| `test_a_local_code_expires_and_wrong_codes_are_rate_limited` | *(async)* `(local_store, clock)` | — | — |
| `test_the_admin_key_works_unchanged_in_a_trusted_local_workspace` | *(async)* `(local_store)` | — | — |
| `test_the_code_command_refuses_a_managed_workspace` | *(async)* `(monkeypatch, capsys)` | — | — |
