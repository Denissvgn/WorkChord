# test_supplier_quota Module

**Path:** `backend/tests/test_supplier_quota.py`

## Description

Supplier accounts: agent measurements, admin commands, lazy window resets, resolution and concurrency.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierActorLink`, `SupplierCorrectionCreate`, `SupplierQuotaMeasurement`, `SupplierAccountUpdate`, `SupplierActorLink`, `SupplierWindowUpdate` |
| `app.services` | `supplier_quota_service`, `supplier_run_service`, `admin_elevation`, `admin_elevation` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.supplier_quota_service` | `SupplierQuotaError`, `SupplierQuotaService`, `month_bounds`, `read_access` |
| `app.services.upgrade_service` | `alembic_config` |
| `asyncio` | `asyncio` |
| `datetime` | `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `importlib` | `importlib` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `create_engine`, `func`, `inspect`, `select`, `update` |
| `tests.test_admin_step_up` | `LOCAL_TOKEN`, `elevate`, `key_client`, `local_store`, `mint`, `provider`, `set_role`, `client`, `step_up_refused` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_supplier_quota.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_supplier_quota.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock` | `(monkeypatch)` | `@pytest.fixture` | — |
| `operator_key` | `(monkeypatch)` | `@pytest.fixture` | — |
| `_client` | `()` | — | — |
| `_store` | *(async)* `(factory, scenario)` | — | An operator identity, a PM reader, and both scenario actors bound to one Claude catalog model. |
| `_measurement` | `(used, *, observed = NOW, resets = RESETS, **extra)` | — | — |
| `_worker` | `(scenario, index = 0)` | — | — |
| `_subscription_account` | *(async)* `(factory, actor_ids, *, name = 'Claude subscription')` | — | — |
| `test_a_tasks_read_worker_is_refused_the_usage_report_over_rest_with_the_next_step` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `_ledger` | *(async)* `(factory, account_id)` | — | — |
| `test_agent_measurement_sets_the_weekly_window_on_the_assigned_account` | *(async)* `(delivery_store, clock, operator_key, auth_mode, monkeypatch)` | `@pytest.mark.parametrize('auth_mode', ['trusted_local', 'managed'])` | — |
| `test_same_provider_and_harness_accounts_keep_separate_usage` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_admin_creates_an_api_account_sets_limits_and_enters_observations` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it` | *(async)* `(delivery_store, clock)` | — | — |
| `test_concurrent_updates_never_lose_a_change` | *(async)* `(delivery_store, clock)` | — | — |
| `test_unlink_merge_and_ambiguous_resolution` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_an_admin_confirms_an_automatic_assignment_in_place` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_measurement_validation_and_refusals` | *(async)* `(delivery_store, clock)` | — | — |
| `test_month_bounds_follow_the_billing_day` | `()` | — | — |
| `test_supplier_account_migration_applies_and_downgrades` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
| `test_assignment_migration_recovers_current_link_origin` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
| `test_planning_readers_see_percentages_only` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_measurement_in_flight_rechecks_the_link_and_state_under_the_lock` | *(async)* `(delivery_store, clock)` | — | — |
| `test_window_keys_and_session_limits_are_bounded` | *(async)* `(delivery_store, clock)` | — | — |
| `_supplier_writes` | `(account_id, actor_id)` | — | Every supplier account write, with a body the route accepts; the refusals come before the body matters. |
| `_confirmed_write` | `(method, path)` | — | Cost limit, quota window and allocation writes ask a session for a fresh confirmation. |
| `_linked_api_account` | *(async)* `(factory, actor_id)` | — | An API account with a month total and one linked agent, made by an internal call. |
| `_code` | `(response)` | — | — |
| `test_a_trusted_local_browser_writes_supplier_accounts_only_after_a_local_admin_code` | *(async)* `(local_store, monkeypatch)` | — | — |
| `test_a_signed_in_admin_confirms_supplier_limit_and_allocation_changes` | *(async)* `(managed_store, provider, monkeypatch)` | — | — |
| `test_session_limit_ordering_is_per_actor_and_includes_session_only_reports` | *(async)* `(delivery_store, clock)` | — | — |
