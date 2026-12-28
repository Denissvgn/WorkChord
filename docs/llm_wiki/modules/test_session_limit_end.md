# test_session_limit_end Module

**Path:** `backend/tests/test_session_limit_end.py`

## Description

After an agent's session limit, automatic work waits for a new reading of this agent or an admin's entry.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.cli.iteration_ci` | `Hold` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.supplier_quota` | `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.schemas.supplier_quota` | `SupplierAccountMerge`, `SupplierActorLink`, `SupplierObservationCreate`, `SupplierQuotaMeasurement` |
| `app.services` | `supplier_quota_service` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.utils.time` | `as_utc` |
| `asyncio` | `asyncio` |
| `datetime` | `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_iteration_limits` | `snapshot` |
| `tests.test_iteration_wake_server` | `_model`, `_poll_with` |
| `tests.test_mcp_quota_card_tools` | `call` |
| `tests.test_quota_observation` | `H`, `NOW`, `RESETS`, `SECOND`, `_agent_capacity`, `_allowed`, `_client`, `_enter`, `_gate`, `_measurement`, `_report`, `_seen`, `_store`, `_subscription_account`, `_worker`, `clock`, `delivery_store`, `run_clock`, `supplier_clock` |
| `tests.test_supplier_cost_limits` | `_allocate`, `_api_account` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_session_limit_end.py"]
    n1 --> n0
    click n1 "../modules/test_session_limit_end.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_limited` | *(async)* `(factory, scenario, clock, *, used = 40)` | — | Two agents of one account. The first one reported a session limit that ends at END. |
| `_enter_window` | *(async)* `(factory, account, window, at)` | — | — |
| `test_the_clock_alone_ends_a_pause_without_a_permission` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_report_of_the_agent_itself_frees_it` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reading_that_still_names_an_ended_limit_frees_the_agent` | *(async)* `(delivery_store, clock, route, named)` | `@pytest.mark.parametrize('named', [timedelta(0), -H], ids=['the end', 'a time before the end'])`, `@pytest.mark.parametrize('route', ['REST', 'MCP'])` | — |
| `_report_without_window` | *(async)* `(factory, actor, clock, **extra)` | — | — |
| `test_a_report_without_a_counted_window_does_not_free_the_agent` | *(async)* `(delivery_store, clock, report)` | `@pytest.mark.parametrize('report', ['no window', 'no window, the ended time', 'a newer reading is recorded', 'a session window'])` | — |
| `test_a_report_without_a_window_can_still_set_a_new_limit` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_report_without_a_limit_or_a_window_ends_a_limit_that_still_runs` | *(async)* `(delivery_store, clock, extra)` | `@pytest.mark.parametrize('extra', [{}, {'session_limited_until': NOW + H - SECOND}], ids=['no limit', 'a time that is over'])` | — |
| `test_a_late_report_sets_no_limit_that_a_newer_one_did_not_show` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reading_from_before_the_end_that_shows_no_limit_counts_when_it_arrives_late` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_person_who_changes_the_account_ends_the_hold` | *(async)* `(delivery_store, clock, act)` | `@pytest.mark.parametrize('act', ['another account', 'merge', 'unlink and link', 'confirm the same account'])` | — |
| `test_a_limit_is_over_only_when_agent_and_server_clock_have_passed_it` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_entry_of_an_admin_frees_the_agent_for_good` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_reading_that_does_not_answer_for_the_agent_frees_nobody` | *(async)* `(delivery_store, clock, reading)` | `@pytest.mark.parametrize('reading', ['peer', 'entry before the end', 'window of another model', 'another account'])` | — |
| `test_an_entry_for_a_window_of_one_of_its_models_frees_the_agent` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_entry_stamped_ahead_does_not_end_a_limit_that_still_runs` | *(async)* `(delivery_store, clock)` | — | — |
| `test_other_kinds_of_quota_keep_their_own_rules` | *(async)* `(delivery_store, clock)` | — | — |
| `test_the_host_check_reports_an_unchanged_figure_once` | *(async)* `(delivery_store, clock, tmp_path)` | — | — |
| `test_two_entries_at_the_same_time_both_count` | *(async)* `(delivery_store, clock)` | — | — |
| `test_an_entry_and_a_new_limit_at_the_same_time_keep_the_limit` | *(async)* `(delivery_store, clock)` | — | — |
| `test_a_limit_reported_before_the_entry_has_the_lock_is_kept` | *(async)* `(delivery_store, clock, monkeypatch)` | — | The entry has found the agent waiting. Before it locks the row, the agent reports the next limit. |
