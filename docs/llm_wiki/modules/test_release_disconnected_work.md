# test_release_disconnected_work Module

**Path:** `backend/tests/test_release_disconnected_work.py`

## Description

A PM takes work away from a stale or disabled team actor without postponing the task.

Readiness is required to receive work, never to lose it: cancelling, releasing and
draining need only that the owner belongs to the caller's team.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamTopologyMember`, `TaskEvent` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task` |
| `app.schemas.agent_team_setup` | `AgentTeamMaster` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService` |
| `app.services.identity_service` | `initialize_control_plane` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology`, `routing_base`, `apply_manifest` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |
| `tests.test_team_pm_recovery` | `DATABASES`, `recovery_api` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_release_disconnected_work.py"]
    n1 --> n0
    click n1 "../modules/test_release_disconnected_work.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `members` | `(team)` | — | — |
| `make_stale` | *(async)* `(db, team, *keys)` | — | Leave the named members, or every non-PM member, without a recent poll. |
| `disable_owner` | *(async)* `(db, team, key, how)` | — | — |
| `queue_revision` | *(async)* `(factory, actor_id)` | — | — |
| `stale_execution` | *(async)* `(db, task, worker, *, lease = -timedelta(hours=1))` | — | Give an active task an accepted assignment, a running run and a claim of one worker. |
| `tuple_of` | `(item)` | — | — |
| `test_pm_cancels_queued_work_of_a_stale_or_disabled_owner` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport, owner)` | `@pytest.mark.parametrize('owner', ['stale', 'disabled', 'member_disabled'])`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@DATABASES` | — |
| `test_pm_releases_stale_execution_when_no_team_actor_is_ready` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@DATABASES` | — |
| `test_release_and_drain_refuse_healthy_ownership_and_stale_fences` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch)` | `@DATABASES` | — |
| `test_drain_takes_every_queued_assignment_and_stale_run_in_one_audited_call` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@DATABASES` | — |
| `admin_patch` | *(async)* `(factory, monkeypatch, key, actor_id, payload, *, drain = False)` | — | — |
| `test_disabling_an_actor_never_silently_leaves_it_holding_work` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, actor_factory, monkeypatch, credential)` | `@pytest.mark.parametrize('credential', ['admin_actor', 'admin_key'])`, `@DATABASES` | — |
| `test_team_setup_refuses_to_disable_a_member_that_holds_work` | *(async)* `(db_session, team_member_factory, task_factory)` | `@pytest.mark.sqlite` | — |
| `test_assignee_change_refuses_a_queued_assignment_of_another_profile` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch)` | `@DATABASES` | — |
| `test_drain_refuses_live_verification_as_release_does` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@DATABASES` | — |
