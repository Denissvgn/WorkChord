# test_supplier_cost_limits Module

**Path:** `backend/tests/test_supplier_cost_limits.py`

## Description

Supplier limits: API cost totals and per-agent allocations, reservations at run start, weekly dispatch holds.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.cli.iteration_dispatch` | `SUPPLIER_LIMIT_HOLDS`, `_begin_refused` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.identity` | `WorkspaceAuthorityState` |
| `app.models.supplier_quota` | `SupplierCostAllocation`, `SupplierDispatchHold`, `SupplierLimitNotice`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierRunCharge` |
| `app.models.task` | `Task` |
| `app.schemas.execution_usage` | `ExecutionUsageWrite`, `UsagePricingBasis` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierActorLink`, `SupplierAllocationSet`, `SupplierCorrectionCreate`, `SupplierQuotaMeasurement`, `SupplierWindowUpdate` |
| `app.services` | `agent_work_service`, `backlog_snapshot_service`, `execution_usage_service`, `supplier_limit_service`, `supplier_quota_service`, `supplier_run_service`, `work_metrics` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.execution_usage_service` | `ExecutionUsageService` |
| `app.services.supplier_limit_service` | `SupplierLimitService`, `allocation_remaining` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.services.supplier_run_service` | `SupplierRunService` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils` | `time` |
| `app.utils.time` | `as_utc` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `create_engine`, `func`, `inspect`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_maintenance_window` | `_begin_work`, `_store` |
| `tests.test_schedule_follows_actual_dates` | `NOW`, `_begin_next`, `_client`, `_seed`, `_submit` |
| `tests.test_supplier_quota` | `NOW`, `RESETS`, `_measurement`, `_subscription_account`, `_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_supplier_cost_limits.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_supplier_cost_limits.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (25) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock` | `(monkeypatch)` | `@pytest.fixture` | One clock for work, supplier quota and usage reports; it moves only when the test moves it. |
| `operator_key` | `(monkeypatch)` | `@pytest.fixture` | — |
| `_api_account` | *(async)* `(factory, actor_ids, *, limit = '100', charge = '30', **extra)` | — | — |
| `_allocate` | *(async)* `(factory, account_id, actor_id, amount, reason = 'Share of the team total')` | — | — |
| `_report` | *(async)* `(factory, actor_id, run_id, start, end, report_id = 'attempt-1', **values)` | — | — |
| `_report_run` | *(async)* `(factory, actor_id, run_id, report_id = 'attempt-1', **values)` | — | Report a finished run's usage over its own interval. |
| `_month` | *(async)* `(factory, account_id)` | — | — |
| `_charge` | *(async)* `(factory, run_id)` | — | — |
| `_notices` | *(async)* `(factory, account_id)` | — | — |
| `_start` | *(async)* `(factory, actor_id, task_id, started_at)` | — | A run as begin creates it, followed by the supplier hook begin calls, in one transaction. |
| `_refused` | `(response, code)` | — | — |
| `test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_parallel_run_starts_of_several_agents_cannot_reserve_beyond_the_total` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_used_up_weekly_window_holds_dispatch_until_its_measured_reset` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_queue_reads_supplier_limits_once_however_many_rows_it_has` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_agent_leaving_an_account_gives_its_allocation_back` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_dispatcher_holds_lanes_on_supplier_refusals_and_records_them_as_noncommit` | `()` | — | — |
| `test_cost_limit_migration_applies_and_downgrades` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
