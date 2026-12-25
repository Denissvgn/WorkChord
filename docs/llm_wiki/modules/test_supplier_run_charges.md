# test_supplier_run_charges Module

**Path:** `backend/tests/test_supplier_run_charges.py`

## Description

Each agent run changes its supplier account's quota once: estimates, measurements, usage reports and flags.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.commands` | `command_transaction` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentHarnessSession`, `AgentTaskAssignment` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.models.supplier_quota` | `SupplierQuotaLedgerEntry`, `SupplierQuotaWindowState`, `SupplierRunCharge`, `SupplierWeightSample`, `SupplierModelSetting` |
| `app.schemas.agent` | `AgentRunCreate` |
| `app.schemas.execution_usage` | `ExecutionUsageWrite`, `UsagePricingBasis` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierActorLink`, `SupplierAllocationSet`, `SupplierObservationCreate`, `SupplierQuotaMeasurement`, `SupplierRunAttribution`, `SupplierCorrectionCreate` |
| `app.services` | `agent_service`, `execution_usage_service`, `supplier_capacity_service`, `supplier_limit_service`, `supplier_quota_service`, `supplier_run_service` |
| `app.services.agent_service` | `AgentService` |
| `app.services.execution_usage_service` | `ExecutionUsageService` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService`, `SupplierCapacityService`, `SupplierCapacityService` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.services.supplier_run_service` | `SupplierRunService`, `card_estimate`, `linked_model_card` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils.time` | `as_utc` |
| `asyncio` | `asyncio` |
| `datetime` | `date`, `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa`, `create_engine`, `func`, `inspect`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_supplier_quota` | `OPERATOR`, `PM`, `_client`, `_measurement`, `_store`, `_subscription_account`, `operator_key` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_supplier_run_charges.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_supplier_run_charges.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock` | `(monkeypatch, frozen_clock)` | `@pytest.fixture` | — |
| `_grant` | *(async)* `(factory, scenario)` | — | — |
| `_start` | *(async)* `(factory, actor_id, task_id, started_at)` | — | A run as begin creates it, followed by the supplier hook begin calls. |
| `_end` | *(async)* `(factory, run_id, ended_at, status = 'succeeded')` | — | — |
| `_measure` | *(async)* `(factory, actor_id, used, observed)` | — | — |
| `_matched_session` | *(async)* `(factory, run_id)` | — | Supply the identity and primary worker session normally captured by a model-bound begin. |
| `_activity` | *(async)* `(factory, run_id, **changes)` | — | — |
| `_attribute` | *(async)* `(factory, run_id, **changes)` | — | — |
| `_weekly` | *(async)* `(factory, account_id)` | — | — |
| `_entries` | *(async)* `(factory, account_id, kinds = None)` | — | — |
| `_charge` | *(async)* `(factory, run_id)` | — | — |
| `_report` | `(start, end, report_id = 'attempt-1', **overrides)` | — | — |
| `_report_usage` | *(async)* `(factory, actor_id, run_id, report)` | — | — |
| `_api_account` | *(async)* `(factory, actor_ids, *, charge = '10', name = 'OpenAI team', harness = None)` | — | — |
| `_month` | *(async)* `(factory, account_id)` | — | — |
| `_observed_attempt` | *(async)* `(factory, scenario, clock, *, status = 'succeeded', matched = True, after = 23)` | — | — |
| `test_an_unattributable_reading_still_settles_the_account` | *(async)* `(delivery_store, clock, status, matched, evidence, reason)` | `@pytest.mark.parametrize(('status', 'matched', 'evidence', 'reason'), [('succeeded', True, {'worker_sessions': 6, 'planner_sessions': 3, 'reviewer_sessions': 4}, 'mixed_sessions'), ('succeeded', True, {'reviewer_sessions': 1}, 'mixed_sessions'), ('succeeded', True, {'other_sessions': 1}, 'mixed_sessions'), ('canceled', True, {'active_seconds': 900, 'waiting_seconds': 2700}, 'incomplete_run'), ('succeeded', False, {}, 'missing_session_coverage'), ('succeeded', True, {'coverage': 'partial'}, 'missing_session_coverage'), ('succeeded', True, {'worker_sessions': 2}, 'session_count_mismatch'), ('succeeded', True, {'observed_model': 'different'}, 'model_unverified'), ('succeeded', True, {'active_seconds': 600}, 'unaccounted_time'), ('succeeded', True, {'active_seconds': 180, 'waiting_seconds': 3420}, 'insufficient_active_time')])` | — |
| `test_attribution_requires_admin_and_a_matching_pair_and_is_idempotent` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_a_review_session_without_a_run_conflicts_with_an_isolated_claim` | *(async)* `(delivery_store, clock)` | — | — |
| `test_flat_display_gives_an_interval_and_no_zero_weight_sample` | *(async)* `(delivery_store, clock)` | — | — |
| `test_whole_percentage_history_does_not_determine_a_rate_or_waive_exhaustion` | *(async)* `(delivery_store, clock)` | — | — |
| `test_legacy_sample_and_cached_median_are_audit_only_without_a_review` | *(async)* `(delivery_store, clock)` | — | — |
| `test_reset_between_observations_cannot_yield_a_rate` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_subscription_run_is_estimated_then_measured_and_writes_a_weight_sample` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_unmeasured_run_is_flagged_and_keeps_its_estimate_until_the_next_measurement` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_measurement_during_a_run_keeps_the_run_estimated` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_api_usage_report_changes_the_quota_exactly_once` | *(async)* `(delivery_store, clock)` | — | — |
| `test_same_provider_api_accounts_keep_their_run_charges_after_a_move` | *(async)* `(delivery_store, clock)` | — | — |
| `test_moving_a_subscription_agent_keeps_running_estimates_on_the_original_account` | *(async)* `(delivery_store, clock)` | — | — |
| `test_unreported_unconvertible_partial_and_simulated_api_runs` | *(async)* `(delivery_store, clock)` | — | — |
| `test_card_estimates_use_the_single_active_card_and_snapshot_its_prices` | *(async)* `(delivery_store, clock, monkeypatch)` | — | — |
| `test_card_estimates_read_the_linked_model_card_row` | *(async)* `(delivery_store, clock)` | — | — |
| `test_card_estimate_rules` | `()` | — | — |
| `test_card_estimate_honours_the_price_end_date` | `()` | — | — |
| `test_a_run_after_the_card_price_ends_is_not_charged_at_it` | *(async)* `(delivery_store, clock, monkeypatch, until, with_basis, expected)` | `@pytest.mark.parametrize('until, with_basis, expected', [(NOW.date() - timedelta(days=1), False, ('provisional', 'unconvertible', Decimal('10.000000'))), (NOW.date() - timedelta(days=1), True, ('pricing_basis', 'none', Decimal('2.000000'))), (NOW.date(), False, ('card_estimate', 'none', Decimal('4.000000')))])` | — |
| `test_parallel_reports_from_several_agents_of_one_supplier` | *(async)* `(delivery_store, clock)` | — | — |
| `test_parallel_subscription_runs_and_measurements_count_each_run_once` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_person_observation_overrides_the_calculated_api_total` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reset_with_an_open_estimate_keeps_the_ledger_equal_to_used_plus_estimated` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_measurement_and_a_usage_report_from_the_same_agent_at_once` | *(async)* `(delivery_store, clock)` | — | — |
| `test_run_charge_migration_applies_and_downgrades` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
