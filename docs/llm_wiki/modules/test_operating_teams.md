# test_operating_teams Module

**Path:** `backend/tests/test_operating_teams.py`

## Description

Operating membership is independent of identity, runtime and allocation.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.models.agent` | `AgentActor` |
| `app.models.calendar` | `Calendar` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeamEvent` |
| `app.models.project` | `Initiative`, `Project` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.routers.export` | `_process_import` |
| `app.schemas.operating_teams` | `ActorRef`, `OperatingTeamChange`, `OperatingTeamCreate`, `TeamMapping` |
| `app.schemas.project` | `InitiativeCreate`, `InitiativeUpdate`, `ProjectCreate`, `ProjectUpdate` |
| `app.schemas.team` | `TeamMemberCreate`, `TeamMemberUpdate` |
| `app.services.operating_teams` | `OperatingTeamService`, `actor_directory`, `initialize_team_policy`, `list_teams`, `require_assignee`, `resolve_project_team`, `teams_required`, `transition_report`, `TEAM_POLICY_KEY` |
| `app.services.project_service` | `ProjectService` |
| `app.services.team_service` | `TeamService` |
| `app.services.team_transition` | `TeamTransition` |
| `app.services.upgrade_service` | `alembic_config` |
| `datetime` | `date`, `datetime`, `timezone` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select`, `sa` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_operating_teams.py"]
    n1 --> n0
    click n1 "../modules/test_operating_teams.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `operator` | `(db)` | — | — |
| `test_directory_visibility_and_reuse` | *(async)* `(db_session, actor_factory, profile_factory)` | — | — |
| `test_archived_agents_do_not_consume_directory_pages` | *(async)* `(db_session, actor_factory, profile_factory)` | — | — |
| `test_scope_and_imports` | *(async)* `(delivery_store)` | — | — |
| `test_new_workspace_requires_registration_and_teams` | *(async)* `(db_session)` | — | — |
| `test_shared_profile_never_grants_sibling_membership` | *(async)* `(db_session, actor_factory, profile_factory)` | — | — |
| `test_backfill_is_reviewed_restartable_and_never_guesses` | *(async)* `(delivery_store)` | — | — |
| `test_upgrading_legacy_scope_does_not_infer_membership` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
