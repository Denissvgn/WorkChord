# test_quota_observation Module

**Path:** `backend/tests/test_quota_observation.py`

## Description

What recorded quota evidence allows: newer readings, expiry, resets, misbound evidence, sharing and access.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_dispatch` | `_supplier_start`, `SUPPLIER_EVIDENCE_HOLDS`, `_supplier_start` |
| `app.cli.iteration_limits` | `SubscriptionGate` |
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierDispatchHold`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.models.task` | `Task` |
| `app.schemas.supplier_quota` | `QuotaObservation`, `SupplierAccountMerge`, `SupplierAllocationSet`, `SupplierActorLink`, `SupplierCapacityRead`, `SupplierCorrectionCreate`, `SupplierObservationCreate`, `SupplierQuotaMeasurement`, `SupplierModelSettingUpdate` |
| `app.services` | `quota_planning`, `work_metrics` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `SupplierQuotaError`, `SupplierQuotaService`, `quota_observation` |
| `app.utils.time` | `as_utc` |
| `asyncio` | `asyncio` |
| `datetime` | `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_limits` | `snapshot` |
| `tests.test_quota_planning` | `_agent`, `_calendar`, `_in_project`, `_issues`, `_iteration`, `_row`, `_work` |
| `tests.test_supplier_capacity` | `clock`, `run_clock` |
| `tests.test_supplier_quota` | `CATALOG_KEY`, `NOW`, `OPERATOR`, `RESETS`, `_client`, `_measurement`, `_store`, `_subscription_account`, `_worker`, `operator_key` |
| `tests.test_supplier_run_charges` | `_api_account`, `_end`, `_entries`, `_grant`, `_start` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_quota_observation.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_quota_observation.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (5) |
| Outbound | `backend` (24) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock` | `(supplier_clock, monkeypatch)` | `@pytest.fixture` | — |
| `_report` | *(async)* `(factory, actor_id, used, *, resets = RESETS, observed, **extra)` | — | — |
| `_agent_capacity` | *(async)* `(factory, actor_id, catalog_key = None)` | — | — |
| `_seen` | *(async)* `(factory, actor_id, catalog_key = None)` | — | — |
| `_rows` | *(async)* `(factory, *models)` | — | Full copies of whole tables, every column included. |
| `_everything` | *(async)* `(factory)` | — | — |
| `test_a_newer_reading_is_shown_before_and_changes_the_plan_after_it_is_recorded` | *(async)* `(delivery_store, clock, tmp_path, stored, newer, hours, left, left_after, findings)` | `@pytest.mark.parametrize(('stored', 'newer', 'hours', 'left', 'left_after', 'findings'), [('23', 24, 76.57, 77, 76, {'supplier_quota_drift'}), ('46', 86, 40, 54, 14, {'supplier_quota_drift', 'supplier_quota_overcommitted'})])` | — |
| `test_a_reading_ends_after_a_day_and_at_the_reset` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reading_near_its_reset_is_valid_only_until_the_reset` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_run_started_after_an_unobserved_reset_does_not_make_the_window_measured` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_session_window_reported_as_the_week_does_not_shorten_it` | *(async)* `(delivery_store, clock)` | — | — |
| `_new_agent` | *(async)* `(factory, name)` | — | One more agent with its own subscription account. |
| `_enter` | *(async)* `(factory, account_id, used, observed, resets = None)` | — | What an admin enters in Quotas, or sends with a reset time. |
| `_recorded` | *(async)* `(factory, account_id)` | — | The window's instances, oldest first, and its holds. |
| `_allowed` | *(async)* `(factory, actor_id)` | — | The observation, the dispatcher's hold for this lane, and the server's own refusal. |
| `_gate` | `(tmp_path, actor_id, account_id, capacity, reading, clock, **changes)` | — | The host check on a live reading of the week, reading capacity as it was fetched. |
| `_held` | `(gate, **options)` | — | Why the host check holds, or None when it allows the next step. |
| `test_what_each_reading_does_to_each_recorded_state` | *(async)* `(delivery_store, clock, tmp_path, recorded)` | `@pytest.mark.parametrize('recorded', RECORDED_STATES)` | Expected results come from the table above; the reset is RESETS in every recorded state. |
| `test_a_reset_entered_too_late_does_not_hide_newer_readings` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_linked_accounts_readings_count_after_one_of_another_login` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_use_entered_after_an_unobserved_reset_leaves_the_reset_open` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_person_who_names_the_assumed_reset_vouches_for_it` | *(async)* `(delivery_store, clock, vouched)` | `@pytest.mark.parametrize('vouched', [True, False])` | — |
| `test_a_corrected_use_is_not_lowered_by_a_session_window` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reset_entered_days_too_far_ahead_can_be_corrected` | *(async)* `(delivery_store, clock, ahead)` | `@pytest.mark.parametrize('ahead', [timedelta(days=9), timedelta(days=30)])` | — |
| `test_a_moved_window_start_stays_after_the_previous_window` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_used_up_session_reported_as_the_week_is_corrected_at_once` | *(async)* `(delivery_store, clock, correction)` | `@pytest.mark.parametrize('correction', ['weekly reading', 'admin', 'admin with the reset'])` | — |
| `test_a_lower_reading_counts_once_its_own_reset_has_passed` | *(async)* `(delivery_store, clock)` | — | The recorded reset is two days late. A lower reading in the last hours waits, the next week's does not. |
| `test_a_hold_outlives_an_early_reset_and_the_observation_says_so` | *(async)* `(delivery_store, clock, tmp_path)` | — | — |
| `test_a_hold_counts_only_for_the_models_of_its_window` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_repeated_report_repeats_its_receipt_and_writes_nothing` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_receipt_names_a_kept_reading_beside_a_counted_one` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_host_check_records_what_the_server_accepts` | *(async)* `(delivery_store, clock, tmp_path)` | — | The real check against the real service: more use, a corrected 100 percent, a new week, and a refusal to send. |
| `test_a_reading_overtaken_while_it_is_sent_leaves_nothing_pending` | *(async)* `(delivery_store, clock, tmp_path)` | — | — |
| `test_a_merge_gives_the_moved_agent_the_observation_of_the_kept_account` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_changed_model_binding_is_judged_by_the_windows_of_the_new_model` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_api_account_starts_the_new_month_with_its_whole_total` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_measured_reset_replaces_an_assumed_one` | *(async)* `(delivery_store, clock)` | — | After an unobserved reset the next one is only projected; a provider can have started the week elsewhere. |
| `test_late_future_and_foreign_readings_allow_nothing` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_paused_session_and_its_end_give_no_permission` | *(async)* `(delivery_store, clock)` | — | — |
| `test_open_work_can_use_up_a_valid_reading` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_worst_window_of_the_model_decides` | *(async)* `(delivery_store, clock)` | — | — |
| `test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ` | *(async)* `(delivery_store, clock)` | — | — |
| `_planned_agent` | *(async)* `(factory, scenario)` | — | One subscription agent that plans by quota, with its task, for the reads that use its capacity. |
| `_reads` | `(ids)` | — | — |
| `test_reads_and_the_plan_preview_write_nothing_and_one_reading_writes_its_rows` | *(async)* `(delivery_store, clock, operator_key)` | — | — |
| `test_a_reader_without_quota_access_learns_no_reading_times` | *(async)* `(delivery_store, clock)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_only_a_current_or_inapplicable_observation_starts_a_lane` | `()` | — | — |
