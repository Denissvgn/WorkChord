# test_quota_drift_projection Module

**Path:** `backend/tests/test_quota_drift_projection.py`

## Description

Quota drift follows the dates a schedule run proposes, and every read of one plan names the same tasks at risk.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.commands` | `command_transaction` |
| `app.database` | `Base`, `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierCostAllocation`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext`, `AgentScheduleCommand` |
| `app.schemas.iteration` | `QuotaReviewDecision` |
| `app.schemas.supplier_quota` | `SupplierQuotaIssue` |
| `app.services` | `quota_planning`, `quota_review`, `work_metrics` |
| `app.services.agent_planning_service` | `AgentPlanningService` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.scheduler_service` | `MissingCalendarYear`, `SchedulerService` |
| `collections` | `defaultdict` |
| `contextlib` | `asynccontextmanager` |
| `datetime` | `UTC`, `date`, `datetime`, `time`, `timedelta` |
| `decimal` | `Decimal` |
| `fastapi` | `Request` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_quota_planning` | `MODELS`, `_agent`, `_calendar`, `_iteration`, `_row`, `_work`, `factory` |
| `tests.test_retained_estimate_revalidation` | `_setup` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_quota_drift_projection.py"]
    n1 --> n0
    click n1 "../modules/test_quota_drift_projection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixed_clock` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `_quota` | `(issues)` | — | The quota findings of any read in the one shape the readiness contract gives them. |
| `_drift` | `(issues)` | — | — |
| `_at_risk` | `(issue)` | — | — |
| `_http` | *(async)* `(factory)` | `@asynccontextmanager` | — |
| `_json` | *(async)* `(call)` | — | — |
| `_changes` | *(async)* `(factory, edits)` | — | Sandbox edits, by task title, in the shape the preview and the batch update share. |
| `_preview` | *(async)* `(factory, iteration_id, edits = None)` | — | — |
| `_readiness` | *(async)* `(factory, iteration_id)` | — | — |
| `_agent_command` | *(async)* `(factory, iteration_id, *, apply)` | — | — |
| `_every_read` | *(async)* `(factory, iteration_id, edits = None)` | — | The quota findings of each way to preview, save and read one plan with the same edits, in this order. |
| `_agreed` | *(async)* `(factory, iteration_id, edits = None)` | — | The one answer that every read gives. |
| `_sum_until` | *(async)* `(factory, iteration_id, last, weight = 1)` | — | An independent sum: the saved open leaves that start on ``last`` or before. |
| `_everything` | *(async)* `(factory)` | — | — |
| `_window` | *(async)* `(db, account, *, used, reset = RESET, key = 'weekly', applies_to = (), observed = NOW)` | — | — |
| `_subscription` | *(async)* `(db, name, *, used, **window)` | — | — |
| `_api` | *(async)* `(db, name, *, limit, used, cycle_day = None, starts = datetime(2026, 12, 1, tzinfo=UTC), resets = datetime(2027, 1, 1, tzinfo=UTC))` | — | — |
| `_plan` | *(async)* `(db, end = date(2026, 12, 31))` | — | — |
| `_lane` | *(async)* `(db, iteration, name, account, *, key = OPUS, weight = '1', hours_a_day = 8.0)` | — | A row of one agent that lays out ``hours_a_day`` hours of work on each working day. |
| `_dated` | `(row, title, hours, start, **fields)` | — | — |
| `_december` | *(async)* `(factory)` | — | 67 points are left and 84 are planned before the reset. The figures are of an observed plan, the tasks are not. |
| `test_moved_work_leaves_the_drift_and_backfill_takes_its_place` | *(async)* `(factory)` | — | — |
| `test_every_read_of_the_same_edits_names_the_same_tasks` | *(async)* `(factory, case)` | `@pytest.mark.parametrize('case', ['replaced', 'cleared'])` | — |
| `test_work_pulled_before_the_reset_raises_a_drift_the_saved_plan_does_not_have` | *(async)* `(factory)` | — | — |
| `test_each_kind_of_task_counts_once_on_the_date_it_has` | *(async)* `(factory)` | — | — |
| `test_a_start_on_the_day_of_the_reset_belongs_to_the_window_at_noon` | *(async)* `(factory, reset, current)` | `@pytest.mark.parametrize(('reset', 'current'), [('11:59', ['Day before']), ('12:00', ['Day before']), ('12:01', ['Day before', 'Reset day'])])` | — |
| `test_reviewed_remaining_effort_and_not_the_first_estimate_fills_the_window` | *(async)* `(factory)` | — | — |
| `test_overlapping_limits_and_accounts_each_count_their_own_work_once` | *(async)* `(factory)` | — | — |
| `test_an_api_budget_has_its_billing_month_and_the_allocation_stays_an_overcommitment` | *(async)* `(factory)` | — | — |
| `test_local_and_unmeasured_work_gets_no_window_and_a_choice_counts_on_its_account` | *(async)* `(factory)` | — | — |
| `test_a_drift_says_when_no_valid_reading_stands_behind_it` | *(async)* `(factory, observed, reset, state, available)` | `@pytest.mark.parametrize(('observed', 'reset', 'state', 'available'), [(NOW - timedelta(hours=25), RESET, 'expired', 5.0), (NOW - timedelta(days=4), datetime(2026, 12, 12, 8, 33, tzinfo=UTC), 'reset', 100.0)])` | — |
| `test_a_run_that_fails_keeps_the_drift_of_the_dates_it_keeps` | *(async)* `(factory)` | — | — |
| `test_a_new_commitment_reports_the_drift_of_its_new_dates` | *(async)* `(factory)` | — | — |
| `test_a_rebaseline_reason_commits_quota_work_again_and_removes_no_quota_finding` | *(async)* `(factory, hours, code)` | `@pytest.mark.parametrize('hours, code', [(4, None), (60, 'supplier_quota_overcommitted')])` | — |
| `test_a_caller_without_amounts_gets_the_projected_drift_masked` | *(async)* `(factory)` | — | — |
| `test_repeated_previews_write_nothing_and_keep_the_operators_decision` | *(async)* `(factory)` | — | — |
