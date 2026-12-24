# test_pm_agent_reopen Module

**Path:** `backend/tests/test_pm_agent_reopen.py`

## Description

A PM agent reopens closed work with the reopen command, which checks manage; nothing else loosens.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `internal_authority` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.delivery_dependency_service` | `reopen_step` |
| `app.services.task_review_projection` | `has_current_acceptance` |
| `app.services.task_status_service` | `TaskStatusService` |
| `httpx` | `httpx` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `select` |
| `tests.test_acceptance_attribution` | `historical_acceptance` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_pm_agent_reopen.py"]
    n1 --> n0
    click n1 "../modules/test_pm_agent_reopen.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(**headers)` | — | — |
| `add_agent` | *(async)* `(factory, *, scopes, role = None, project_id = None, agent_role = 'pm')` | — | — |
| `closed_task` | *(async)* `(factory, scenario)` | — | The scenario's closed leaf, recorded as accepted at its current version. |
| `reopen_body` | `(version)` | — | — |
| `task_state` | *(async)* `(factory, task_id)` | — | — |
| `stale_reopen_tree` | *(async)* `(managed_store)` | `@pytest_asyncio.fixture` | — |
| `assert_tree_still_closed` | *(async)* `(factory, versions, review_id)` | — | — |
| `test_a_pm_agent_reopens_a_closed_task_over_rest` | *(async)* `(managed_store)` | — | — |
| `test_a_planning_pm_reopens_a_stale_leaf_and_its_ancestors` | *(async)* `(managed_store, stale_reopen_tree)` | — | — |
| `test_a_pm_agent_reopens_a_closed_task_over_mcp` | *(async)* `(managed_store)` | — | — |
| `test_agents_without_manage_are_refused_reopen` | *(async)* `(managed_store, stale_reopen_tree, scopes, role, agent_role)` | `@pytest.mark.parametrize(('scopes', 'role', 'agent_role'), [(PM_SCOPES, 'executor', 'pm'), (PM_SCOPES, 'editor', 'pm'), (['planning:read', 'tasks:read', 'tasks:write'], 'manager', 'pm'), (['tasks:read', 'tasks:write', 'work:execute'], 'executor', 'worker'), (PM_SCOPES, None, 'pm')])` | — |
| `test_a_pm_agent_in_another_project_cannot_reopen` | *(async)* `(managed_store, stale_reopen_tree)` | — | — |
| `test_reopen_rolls_back_when_an_active_sibling_already_drives_the_parent` | *(async)* `(managed_store, stale_reopen_tree)` | — | — |
| `test_an_unrelated_rollup_is_refused_and_rolls_back_the_reopen` | *(async)* `(managed_store, stale_reopen_tree, monkeypatch, supplied_child)` | `@pytest.mark.parametrize('supplied_child', [None, 'unrelated_child', 'reopened_leaf'])` | — |
| `test_direct_lifecycle_edits_still_require_execution_or_review` | *(async)* `(managed_store, stale_reopen_tree)` | — | — |
| `test_the_reopen_hold_names_the_pm_agent_and_no_execution_scope` | `()` | — | — |
