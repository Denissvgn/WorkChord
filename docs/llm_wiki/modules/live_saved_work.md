# live_saved_work Module

**Path:** `backend/tests/support/live_saved_work.py`

## Description

Saved work on the real application: one task, its PM, worker and reviewer, and a host that runs the commands in a thread.

The commands use ordinary HTTP clients. Here each of them sends its requests to the application of the test, on the loop
that the test runs in. Quota readings and the state of the plan are scripted, because both would need a supplier.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_supervisor` |
| `app.cli.iteration_ci` | `Hold`, `collect_qualification`, `load_json` |
| `app.cli.iteration_ci_jobs` | `PYTHON` |
| `app.cli.iteration_delivery` | `deliver`, `runner_version` |
| `app.cli.iteration_recovery` | `Resumption` |
| `app.main` | `app` |
| `app.models.agent` | `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfileSkill` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.pm_harness_service` | `SESSION_PREFIX` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `contextlib` | `asynccontextmanager` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `platform` | `platform` |
| `qualify_iteration_job` | `issue_job` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `sqlalchemy` | `delete`, `select` |
| `subprocess` | `subprocess` |
| `tests.support.host_names` | `toml` |
| `tests.support.merge` | `record_verified_merge` |
| `tests.support.saved_work` | `repository_state`, `unwritten` |
| `tests.test_agent_routing_wave6_qualification` | `_assessment_command` |
| `tests.test_iteration_coordinator` | `acknowledge_runtimes`, `routed_task_workspace` |
| `tests.test_iteration_release` | `REPO`, `commit`, `git` |
| `tests.test_pm_harnesses_and_ownership` | `ADMIN`, `attach_installation`, `new_key` |
| `types` | `SimpleNamespace` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/live_saved_work.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/live_saved_work.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHub](../entities/GitHub.md) | 49 | `iteration_publish.GitHubCli` | The real provider adapter: Git talks to a bare repository, and `gh` to pull requests in memory. |
| [LiveWorld](../entities/LiveWorld.md) | 121 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `live_world` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys)` | `@asynccontextmanager` | — |
