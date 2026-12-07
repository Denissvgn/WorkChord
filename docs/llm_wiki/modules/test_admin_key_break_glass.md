# test_admin_key_break_glass Module

**Path:** `backend/tests/test_admin_key_break_glass.py`

## Description

The static admin key as a break-glass credential: its use is visible, and it lets
the first signed-in person claim the workspace once while nobody administers it.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings`, `get_settings` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceAuthorityState`, `WorkspaceMembership` |
| `app.services.admin_key_usage` | `admin_key_client_kind`, `record_admin_key_use` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `logging` | `logging` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `tests.test_workspace_admin_authority` | `ADMIN_KEY`, `client`, `key_client`, `set_role` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/app/services/admin_key_usage.py"]
    n3["backend/app/utils/time.py"]
    n4["backend/tests/test_admin_key_break_glass.py"]
    n5["backend/tests/test_delivery_scenarios.py"]
    n6["backend/tests/test_managed_authority.py"]
    n7["backend/tests/test_workspace_admin_authority.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n5
    n7 --> n1
    n7 --> n3
    n7 --> n5
    n7 --> n6
    click n0 "../modules/config.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/admin_key_usage.md"
    click n3 "../modules/time.md"
    click n4 "../modules/test_admin_key_break_glass.md"
    click n5 "../modules/test_delivery_scenarios.md"
    click n6 "../modules/test_managed_authority.md"
    click n7 "../modules/test_workspace_admin_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [admin_key_usage](../modules/admin_key_usage.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |
| Outbound | [test_workspace_admin_authority](../modules/test_workspace_admin_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_client_kind_comes_from_the_user_agent` | `(user_agent, kind)` | `@pytest.mark.parametrize('user_agent, kind', [('python-httpx/0.28.1', 'cli'), ('WorkChord-CLI/1.14', 'cli'), ('curl/8.7.1', 'script'), ('Wget/1.21.4', 'script'), (BROWSER, 'browser'), ('python-requests/2.32', 'other'), ('', 'other'), (None, 'other')])` | — |
| `key_state` | *(async)* `(factory)` | — | — |
| `backdate_key_use` | *(async)* `(factory, seconds)` | — | — |
| `test_key_use_is_recorded_throttled_and_readable_by_admins` | *(async)* `(managed_store)` | — | — |
| `test_non_admins_cannot_read_key_usage` | *(async)* `(managed_store, role)` | `@pytest.mark.parametrize('role', [None, 'member'])` | — |
| `test_an_invalid_key_records_nothing` | *(async)* `(managed_store)` | — | — |
| `test_key_use_is_not_written_behind_the_maintenance_fence` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `claim` | `(person, key = ADMIN_KEY)` | — | — |
| `claim_audits` | *(async)* `(factory)` | — | — |
| `test_first_signed_in_person_claims_the_workspace_once` | *(async)* `(managed_store, caplog)` | — | — |
| `test_claim_is_refused_while_a_person_administers_the_workspace` | *(async)* `(managed_store, holder_role)` | `@pytest.mark.parametrize('holder_role', ['owner', 'operator'])` | — |
| `test_a_disabled_admin_does_not_block_the_claim` | *(async)* `(managed_store)` | — | — |
| `test_claim_refuses_a_wrong_key_and_other_credentials` | *(async)* `(managed_store)` | — | — |
| `test_a_non_ascii_key_is_an_ordinary_mismatch` | *(async)* `(managed_store, key)` | `@pytest.mark.parametrize('key', ['ключ-администратора', ADMIN_KEY + 'é', 'é' * 40])` | — |
| `test_two_concurrent_claims_make_exactly_one_owner` | *(async)* `(managed_store, attempt)` | `@pytest.mark.parametrize('attempt', range(3))` | — |
| `test_a_trusted_local_browser_has_no_person_to_claim_the_workspace` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_bootstrap_follows_the_same_no_admin_yet_rule` | *(async)* `(managed_store)` | — | — |
