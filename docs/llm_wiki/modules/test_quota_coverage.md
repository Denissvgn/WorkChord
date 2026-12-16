# test_quota_coverage Module

**Path:** `backend/tests/test_quota_coverage.py`

## Description

Reviewed quota coverage and source stability across activation, dispatch and settlement.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentRun`, `TaskEvent` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierRunCharge` |
| `app.schemas.agent` | `AgentActorCreate`, `AgentActorUpdate` |
| `app.schemas.supplier_quota` | `AgentQuotaRepair`, `SupplierAccountUpdate`, `SupplierActorLink` |
| `app.services` | `operating_teams` |
| `app.services.agent_service` | `AgentService` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.quota_coverage` | `QuotaCoverageService`, `require_coverage`, `resolve_coverage` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.services.supplier_run_service` | `SupplierRunService` |
| `app.services.upgrade_service` | `alembic_config` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_supplier_quota` | `OPERATOR`, `PM`, `_client`, `_store`, `_subscription_account`, `operator_key` |
| `tests.test_supplier_run_charges` | `NOW`, `_api_account`, `_grant`, `_report`, `_report_usage`, `clock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_quota_coverage.py"]
    n1 --> n0
    click n1 "../modules/test_quota_coverage.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_dispatch_quota_refresh_keeps_the_selected_catalog_loaded` | *(async)* `(delivery_store)` | — | — |
| `test_report_and_versioned_admin_repair` | *(async)* `(delivery_store, operator_key)` | — | — |
| `test_mixed_local_run_has_no_supplier_charge_after_report_or_relink` | *(async)* `(delivery_store, clock)` | — | — |
| `test_activation_for_each_role_and_source` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_racing_unlink_cannot_leave_untracked_work` | *(async)* `(delivery_store, clock)` | — | — |
| `test_migration_repeats_without_guessing_or_duplicating` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
