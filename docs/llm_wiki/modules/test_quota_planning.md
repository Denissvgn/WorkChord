# test_quota_planning Module

**Path:** `backend/tests/test_quota_planning.py`

## Description

Agent rows plan by supplier quota and a target per model; people, hybrid and other rows plan by days.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.cli.iteration_ci_jobs` | `Hold` |
| `app.cli.iteration_dispatch` | `_capacity` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.calendar` | `Calendar` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.supplier_quota` | `IterationModelTarget`, `SupplierAccount`, `SupplierModelSetting`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierCostAllocation` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberCapacityAdjustment`, `TeamMemberProfile`, `Vacation` |
| `app.schemas.iteration` | `QuotaReviewDecision` |
| `app.services` | `quota_planning`, `work_metrics`, `quota_review` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `supplier_quota_issue_params`, `supplier_quota_issue_text` |
| `app.services.plan_checkpoints` | `plan_checkpoints` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.task_service` | `TaskService` |
| `app.services.team_service` | `TeamService` |
| `datetime` | `UTC`, `date`, `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `fastapi` | `Request` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.test_agent_definition_gaps` | `BRIEF` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_quota_planning.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_quota_planning.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (5) |
| Outbound | `backend` (28) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

> All 33 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_plan_quota_advisory_codes_match_server` | `()` | — | — |
| `clock` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `factory` | *(async)* `(request, sqlite_engine)` | `@pytest_asyncio.fixture(params=[pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
| `_calendar` | `() -> Calendar` | — | — |
| `_iteration` | `(name: str, start: date, end: date, calendar: Calendar) -> Iteration` | — | — |
| `_row` | `(iteration: Iteration, profile: TeamMemberProfile, name: str, percent: int = 100) -> TeamMember` | — | — |
| `_work` | `(member: TeamMember, title: str, hours: float, **fields) -> Task` | — | — |
| `_account` | *(async)* `(db, *, used: str \| None = '46') -> SupplierAccount` | — | — |
| `_agent` | *(async)* `(db, name: str, catalog_key: str, account: SupplierAccount \| None, weight: str \| None) -> tuple[TeamMemberProfile, AgentModelCatalogEntry]` | — | An agent profile whose dispatchable actor draws on ``account`` with ``catalog_key`` as its default model. |
| `_a2` | *(async)* `(db, *, opus_hours = (40,), targets = True, opus_percent = 100)` | — | Worked example A2: Opus 40 h, Sonnet 30 h and Haiku 20 h on a 10-working-day iteration. |
| `_issues` | *(async)* `(db, iteration_id)` | — | — |
| `_by_model` | `(plan)` | — | — |
| `test_worked_example_a2_plans_each_model_against_its_share_of_the_projected_quota` | *(async)* `(factory)` | — | — |
| `test_planning_beyond_the_target_names_supplier_model_and_quantities` | *(async)* `(factory)` | — | — |
| `test_quota_rows_ignore_availability_and_the_shared_profile_day_rule` | *(async)* `(factory)` | — | Within the target the plan commits although another open iteration books the same profile on the same days. |
| `test_agents_on_one_account_each_hold_their_own_days` | *(async)* `(factory)` | — | The shared limit is the account's; occupied days are each row's and are read for each row alone. |
| `test_two_iterations_that_together_exceed_the_supplier_quota_are_both_told` | *(async)* `(factory)` | — | — |
| `test_drift_names_the_tasks_at_risk_when_less_is_left_than_planned` | *(async)* `(factory)` | — | — |
| `test_old_subscription_median_cannot_silently_clear_a_planning_warning` | *(async)* `(factory)` | — | — |
| `test_unknown_quota_is_reported_without_refusing_the_plan` | *(async)* `(factory)` | — | — |
| `test_people_hybrid_and_agent_rows_without_quota_plan_by_days` | *(async)* `(factory)` | — | — |
| `test_preview_and_apply_agree_and_targets_are_read_and_set_by_route` | *(async)* `(factory)` | — | — |
| `test_dispatch_holds_a_quota_row_on_its_supplier_quota_not_on_shared_days` | `(available, held)` | `@pytest.mark.parametrize(('available', 'held'), [(None, False), (12.5, False), (0, True)])` | — |
| `test_quota_findings_are_reported_on_capacity_without_hiding_the_schedule` | `()` | — | — |
| `_in_project` | *(async)* `(db, iteration: Iteration, name: str) -> Project` | — | — |
| `_put` | *(async)* `(factory, iteration_id, catalog_key, body, authority = None)` | — | PUT a model target; ``authority`` is who the HTTP layer resolves the request to. |
| `test_setting_a_target_needs_planning_write_on_the_project` | *(async)* `(factory)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_target_revisions_only_count_up_and_the_account_must_serve_the_model` | *(async)* `(factory)` | — | — |
| `test_a_closed_iteration_takes_no_target` | *(async)* `(factory)` | — | — |
| `test_shared_overcommit_counts_iterations_the_reader_cannot_read_without_naming_them` | *(async)* `(factory)` | — | — |
| `test_planning_readers_see_hours_and_percentages_never_money` | *(async)* `(factory)` | — | — |
| `test_a_missing_calendar_year_with_quota_rows_is_reported_without_failing` | *(async)* `(factory)` | — | — |
| `test_pace_follows_dated_adjustments_and_absences_as_the_layout_does` | *(async)* `(factory)` | — | — |
| `_readiness` | *(async)* `(factory, iteration_id)` | — | — |
| `test_quota_findings_come_from_the_route_in_the_readers_language_with_their_base` | *(async)* `(factory)` | — | — |
| `test_every_quota_percentage_names_its_base_in_both_languages` | `(issue)` | `@pytest.mark.parametrize('issue', [{'code': 'supplier_quota_overcommitted', 'account_name': 'Claude', 'catalog_key': 'opus', 'quota_unit': 'percent', 'percent_base': 'weekly_window', 'planned_hours': 45.0, 'available_hours': 41.25, 'planned_units': 90.0, 'available_units': 82.5}, {'code': 'supplier_quota_overcommitted', 'account_name': 'Claude', 'catalog_key': None, 'quota_unit': 'percent', 'percent_base': 'weekly_window', 'window_key': 'weekly', 'instance_resets_at': RESETS.isoformat(), 'planned_units': 60.0, 'available_units': 54.0, 'planned_percent': 111.11}, {'code': 'supplier_quota_shared_overcommit', 'account_name': 'Claude', 'quota_unit': 'percent', 'percent_base': 'weekly_window', 'window_key': 'weekly', 'instance_resets_at': RESETS.isoformat(), 'planned_units': 60.0, 'available_units': 54.0, 'planned_percent': 111.11, 'iterations': [{'name': 'First'}, {'name': 'Second'}], 'hidden_iteration_count': 1}, {'code': 'supplier_quota_drift', 'account_name': 'Claude', 'quota_unit': 'percent', 'percent_base': 'weekly_window', 'window_key': 'weekly', 'instance_resets_at': RESETS.isoformat(), 'planned_units': 12.0, 'available_units': 10.0, 'tasks_at_risk': [{'task_id': 7}]}])` | — |
| `test_planning_readers_get_the_planned_share_of_the_window_in_both_languages` | `()` | — | — |
| `test_a_month_window_is_worded_in_each_language_and_the_raw_key_stays_in_the_params` | `(issue)` | `@pytest.mark.parametrize('issue', [{'code': 'supplier_quota_overcommitted', **_MONTH_WINDOW}, {'code': 'supplier_quota_shared_overcommit', **_MONTH_WINDOW, 'iterations': [{'name': 'API'}, {'name': 'Other'}]}, {'code': 'supplier_quota_drift', **_MONTH_WINDOW, 'tasks_at_risk': [{'task_id': 7}]}])` | — |
| `test_an_unknown_quota_window_key_is_shown_as_the_key_itself` | `()` | — | — |
| `test_exact_choice_accounts_once_across_shared_rows_and_nondefault_models` | *(async)* `(factory)` | — | — |
| `test_weekly_drift_disposition_is_one_task_and_one_observation` | *(async)* `(factory, monkeypatch)` | — | — |
