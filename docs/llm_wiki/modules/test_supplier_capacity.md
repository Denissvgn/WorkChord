# test_supplier_capacity Module

**Path:** `backend/tests/test_supplier_capacity.py`

## Description

Model capacity: weights learned from recorded usage, person overrides, and available units and hours.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierModelSetting`, `SupplierQuotaLedgerEntry` |
| `app.models.task` | `Task` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierAllocationSet`, `SupplierModelSettingUpdate`, `SupplierWindowUpdate` |
| `app.services` | `supplier_capacity_service` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService`, `median` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `SupplierQuotaError`, `SupplierQuotaService`, `PERCENT`, `WORKER` |
| `app.services.upgrade_service` | `alembic_config` |
| `contextlib` | `contextmanager` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `create_engine`, `event`, `inspect`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_supplier_quota` | `CATALOG_KEY`, `OPERATOR`, `PM`, `_client`, `_store`, `_subscription_account`, `operator_key` |
| `tests.test_supplier_run_charges` | `NOW`, `_api_account`, `_attribute`, `_matched_session`, `_charge`, `_end`, `_grant`, `_measure`, `_report`, `_report_usage`, `_start`, `_weekly`, `clock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_supplier_capacity.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_supplier_capacity.md"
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
| python | 3 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock` | `(run_clock, monkeypatch)` | `@pytest.fixture` | — |
| `_effort` | *(async)* `(factory, task_id, hours)` | — | — |
| `_read` | *(async)* `(factory, **query)` | — | — |
| `_set` | *(async)* `(factory, account_id, **body)` | — | — |
| `_measured_run` | *(async)* `(factory, clock, actor_id, task_id, start, hours, before, after)` | — | A run measured on its own: a measurement at its start and one at its end. |
| `test_median_of_odd_and_even_samples` | `()` | — | — |
| `test_subscription_weight_is_learned_and_capacity_follows_the_worked_example` | *(async)* `(delivery_store, clock)` | — | — |
| `test_sustained_change_replaces_old_intervals_and_masked_reads_hide_bounds` | *(async)* `(delivery_store, clock)` | — | — |
| `test_quota_samples_are_scoped_to_the_runtime_at_begin` | *(async)* `(delivery_store, clock)` | — | — |
| `test_catalog_edit_keeps_past_charges_and_resets_learning` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_a_person_weight_wins_until_cleared` | *(async)* `(delivery_store, clock)` | — | — |
| `test_missing_account_weight_or_local_model_reads_unknown_or_learning` | *(async)* `(delivery_store, clock)` | — | — |
| `test_api_weight_from_settled_reports_and_worked_example_b` | *(async)* `(delivery_store, clock)` | — | — |
| `test_capacity_routes_and_catalog_and_binding_reads` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `_counted` | `(db)` | `@contextmanager` | — |
| `_add_models` | *(async)* `(factory, account_id, actor_id, first, count)` | — | — |
| `test_catalog_and_binding_reads_take_the_same_queries_for_few_and_many_models` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_window_that_excludes_the_model_is_not_an_input` | *(async)* `(delivery_store, clock)` | — | — |
| `test_model_settings_migration_applies_and_downgrades` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
