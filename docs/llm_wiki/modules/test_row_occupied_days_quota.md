# test_row_occupied_days_quota Module

**Path:** `backend/tests/test_row_occupied_days_quota.py`

## Description

Occupied days of rows at 0 %, in every combination of capacity, by hours and by supplier quota.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentModelBinding` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierModelSetting` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMemberCapacityAdjustment`, `TeamMemberProfile` |
| `app.services.quota_planning` | `QuotaPlanner` |
| `datetime` | `date`, `timedelta` |
| `itertools` | `itertools` |
| `pytest` | `pytest` |
| `sqlalchemy` | `delete`, `select` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.test_agent_dispatchability` | `_membership`, `_topology` |
| `tests.test_quota_planning` | `_account`, `_agent`, `_calendar`, `_in_project`, `_iteration`, `_row`, `_work`, `clock`, `factory` |
| `tests.test_row_occupied_days` | `by_row`, `counted_statements`, `figures_of_a_calculation`, `plan_api`, `projected`, `saved` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/supplier_quota.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/models/team_member.py"]
    n4["backend/app/services/quota_planning.py"]
    n5["backend/tests/support/authority.py"]
    n6["backend/tests/test_agent_dispatchability.py"]
    n7["backend/tests/test_quota_planning.py"]
    n8["backend/tests/test_row_occupied_days.py"]
    n9["backend/tests/test_row_occupied_days_quota.py"]
    n0 --> n2
    n0 --> n3
    n2 --> n0
    n2 --> n3
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n6 --> n0
    n6 --> n2
    n6 --> n3
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n8 --> n2
    n8 --> n3
    n8 --> n5
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_supplier_quota.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/team_member.md"
    click n4 "../modules/quota_planning.md"
    click n5 "../modules/support_authority.md"
    click n6 "../modules/test_agent_dispatchability.md"
    click n7 "../modules/test_quota_planning.md"
    click n8 "../modules/test_row_occupied_days.md"
    click n9 "../modules/test_row_occupied_days_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [quota_planning](../modules/quota_planning.md) |
| Outbound | [support_authority](../modules/support_authority.md) |
| Outbound | [test_agent_dispatchability](../modules/test_agent_dispatchability.md) |
| Outbound | [test_quota_planning](../modules/test_quota_planning.md) |
| Outbound | [test_row_occupied_days](../modules/test_row_occupied_days.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_adjustment` | `(member, first, last, percent)` | — | — |
| `_plan` | `(db, name)` | — | — |
| `_agent_row` | *(async)* `(db, iteration, account, name, percent = 0, *, kind = 'agent', weight = '0.01')` | — | A row of an agent, with what a task needs to choose the agent's model. |
| `test_planned_work_holds_the_days_of_its_dates_on_which_its_row_can_work` | *(async)* `(factory, adjustment, hours)` | `@pytest.mark.parametrize('hours', [4, None], ids=['estimated', 'without estimate'])`, `@pytest.mark.parametrize('adjustment', list(ADJUSTMENTS))` | — |
| `test_a_row_at_zero_percent_holds_planned_days_when_it_plans_by_quota_or_is_lent_a_date` | *(async)* `(factory)` | — | — |
| `test_preview_and_chart_agree_for_a_reader_in_another_team` | *(async)* `(factory)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_a_removed_rate_takes_the_days_out_of_the_saved_plan` | *(async)* `(factory)` | — | — |
| `test_the_chart_asks_the_database_as_often_for_ten_rows_at_zero_percent_as_for_one` | *(async)* `(factory, chosen)` | `@pytest.mark.parametrize('chosen', [False, True], ids=['default models', 'chosen models'])` | — |
| `test_the_chart_asks_who_plans_by_quota_once_and_for_the_rows_at_zero_percent_alone` | *(async)* `(factory, monkeypatch)` | — | — |
| `test_no_row_of_a_closed_iteration_plans_by_quota` | *(async)* `(factory)` | — | — |
