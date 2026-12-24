# test_pm_harnesses_and_ownership Module

**Path:** `backend/tests/test_pm_harnesses_and_ownership.py`

## Description

Verify PM session fencing and project delegation through both transports.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.authority` | `AuthorityError` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment`, `AgentTeamTopology`, `AgentTeamTopologyMember` |
| `app.models.identity` | `CommandAudit`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `AgentTeamConnectApplyRequest`, `AgentTeamConnectPlanRequest` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.identity_service` | `IdentityService`, `initialize_control_plane` |
| `app.services.pm_harness_service` | `INSTALLATION_PREFIX`, `SESSION_PREFIX`, `PMHarnessService` |
| `app.services.pm_ownership_service` | `assignment_pm_at_issue`, `lock_pm_team` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select`, `text` |
| `tests.test_agent_team_setup` | `operator` |
| `tests.test_agent_team_setup_qualification` | `acknowledge_member`, `provision_ready_topology`, `routing_base` |
| `tests.test_team_pm_dispatch` | `assignment_api`, `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_pm_harnesses_and_ownership.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_pm_harnesses_and_ownership.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (22) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `setup` | *(async)* `(monkeypatch, db, factory, auth_mode, tmp_path)` | — | — |
| `create_project` | *(async)* `(db, name, actors, task, auth_mode)` | — | — |
| `assignment` | `(team, base)` | — | — |
| `headers` | `(key)` | — | — |
| `new_key` | `(prefix)` | — | — |
| `attach_installation` | *(async)* `(client, pm, key, model, tmp_path, kind)` | — | — |
| `activate` | *(async)* `(client, installation, expected, token)` | — | — |
| `test_shared_pm_harness_fences_takeover_and_replays_original_receipt` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, transport, auth_mode)` | `@pytest.mark.parametrize('db_session_factory', DATABASES, indirect=True)`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('auth_mode', ['trusted_local', 'managed'])` | — |
| `test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, transport, auth_mode)` | `@pytest.mark.parametrize('db_session_factory', DATABASES, indirect=True)`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('auth_mode', ['trusted_local', 'managed'])` | — |
| `test_busy_sqlite_pm_team_returns_a_retryable_conflict` | *(async)* `(db_session_factory)` | `@pytest.mark.sqlite` | — |
