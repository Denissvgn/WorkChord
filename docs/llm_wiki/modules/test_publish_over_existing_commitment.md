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
| `app.main` | `app` |
| `app.models.identity` | `ProjectMembership`, `WorkspaceMembership` |
| `app.models.task` | `Task` |
| `app.services` | `work_metrics` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.capacity_service` | `CapacityService`, `CapacityService` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.iteration_service` | `IterationService`, `IterationService` |
| `app.services.task_status_service` | `auto_schedule_blockers` |
| `app.services.team_service` | `TeamService`, `TeamService` |
| `datetime` | `UTC`, `datetime` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_capacity_adjustments` | `FIRST`, `SECOND`, `THIRD`, `shared_person` |
| `tests.test_iteration_date_move` | `managed`, `operator` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_publish_over_existing_commitment.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_publish_over_existing_commitment.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
| `test_agent_schedule_preview_reports_the_commitment_check_the_person_preview_does` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, timezone, other_hours, code)` | `@database_engines`, `@pytest.mark.parametrize('timezone, other_hours, code', [('UTC', 10, 'committed_capacity_preexisting'), ('Asia/Tokyo', 10, 'committed_capacity_exceeded')])` | — |
| `checked_commitment_issues` | *(async)* `(db_session_factory, iteration_id)` | — | — |
| `test_an_ended_iteration_never_rechecks_its_past_days` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_running_and_future_iterations_check_from_today_or_their_start` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, now, expected)` | `@database_engines`, `@pytest.mark.parametrize('now, expected', [(datetime(2027, 1, 5, 12, tzinfo=UTC), [THIRD]), (datetime(2026, 12, 30, 12, tzinfo=UTC), [FIRST, THIRD])])` | — |
