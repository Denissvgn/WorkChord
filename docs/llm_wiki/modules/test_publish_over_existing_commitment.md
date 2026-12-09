# test_publish_over_existing_commitment Module

**Path:** `backend/tests/test_publish_over_existing_commitment.py`

## Description

Publishing a schedule over saved commitments that already exceed a shared person's capacity.

A publish may proceed when the only overflow predates it and the publish adds nothing to it; overflow
the publish adds is refused with the person, days, iterations and tasks named. The preview reports the
same outcome, and "today" is the iteration's working date in its project's timezone.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.models.task` | `Task` |
| `app.services` | `work_metrics` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.task_status_service` | `auto_schedule_blockers` |
| `app.services.team_service` | `TeamService` |
| `datetime` | `UTC`, `datetime` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_capacity_adjustments` | `FIRST`, `SECOND`, `shared_person` |
| `tests.test_iteration_date_move` | `managed`, `operator` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/models/task.py"]
    n2["backend/app/services/capacity_service.py"]
    n3["backend/app/services/iteration_service.py"]
    n4["backend/app/services/task_status_service.py"]
    n5["backend/app/services/team_service.py"]
    n6["backend/app/services/work_metrics.py"]
    n7["backend/tests/test_capacity_adjustments.py"]
    n8["backend/tests/test_iteration_date_move.py"]
    n9["backend/tests/test_publish_over_existing_commitment.py"]
    n10["backend/tests/test_review_provenance.py"]
    n11["backend/tests/test_team_pm_dispatch.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n1
    n5 --> n2
    n5 --> n6
    n6 --> n1
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n5
    n7 --> n8
    n7 --> n10
    n7 --> n11
    n8 --> n0
    n8 --> n1
    n8 --> n10
    n8 --> n11
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n9 --> n11
    n10 --> n11
    n11 --> n0
    click n0 "../modules/config.md"
    click n1 "../modules/models_task.md"
    click n2 "../modules/capacity_service.md"
    click n3 "../modules/iteration_service.md"
    click n4 "../modules/task_status_service.md"
    click n5 "../modules/team_service.md"
    click n6 "../modules/services_work_metrics.md"
    click n7 "../modules/test_capacity_adjustments.md"
    click n8 "../modules/test_iteration_date_move.md"
    click n9 "../modules/test_publish_over_existing_commitment.md"
    click n10 "../modules/test_review_provenance.md"
    click n11 "../modules/test_team_pm_dispatch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [capacity_service](../modules/capacity_service.md) |
| Outbound | [iteration_service](../modules/iteration_service.md) |
| Outbound | [task_status_service](../modules/task_status_service.md) |
| Outbound | [team_service](../modules/team_service.md) |
| Outbound | [services_work_metrics](../modules/services_work_metrics.md) |
| Outbound | [test_capacity_adjustments](../modules/test_capacity_adjustments.md) |
| Outbound | [test_iteration_date_move](../modules/test_iteration_date_move.md) |
| Outbound | [test_review_provenance](../modules/test_review_provenance.md) |
| Outbound | [test_team_pm_dispatch](../modules/test_team_pm_dispatch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `restore_settings` | `()` | `@pytest.fixture(autouse=True)` | — |
| `shared_half_rows` | *(async)* `(db, profile_factory, team_member_factory, timezone = 'UTC')` | — | One person at 50% in two projects' iterations: 4 productive hours a day in each, 8 together. |
| `committed` | `(row, project, title, day, hours, status = 'active')` | — | Work already published for ``day``: its saved baseline holds ``hours`` of the person's day. |
| `new_work` | `(row, project, hours)` | — | — |
| `preview` | *(async)* `(api, iteration_id)` | — | — |
| `publish` | *(async)* `(api, iteration_id, body)` | — | — |
| `commitment_issues` | `(issues)` | — | — |
| `test_publish_proceeds_over_todays_overflow_it_does_not_add_to` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_overflow_the_publish_adds_is_refused_with_its_cause_and_previewed_alike` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, timezone, other_hours, refused)` | `@database_engines`, `@pytest.mark.parametrize('timezone, other_hours, refused', [('UTC', 10, False), ('Asia/Tokyo', 10, True), ('Asia/Tokyo', 6, True)])` | — |
| `test_reading_the_overflow_names_its_cause_without_refusing_status_changes` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
