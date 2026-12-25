# test_own_work_history Module

**Path:** `backend/tests/test_own_work_history.py`

## Description

Each way a task's status or executor can change, and whether an owner may still accept the work as their own.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.identity` | `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.models.user_session` | `UserSession` |
| `app.schemas.github` | `GitHubStatusAutomationRuleCreate` |
| `app.services` | `delivery_merge_gate`, `task_domain_service` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.backlog_snapshot_service` | `BacklogSnapshotService` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.identity_service` | `digest`, `bind_verified_system` |
| `app.services.owner_acceptance` | `REFUSALS`, `foreign_execution` |
| `app.utils.time` | `utc_now` |
| `contextlib` | `asynccontextmanager` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select`, `update` |
| `tests.test_delivery_merge_gate` | `agent_api` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_owner_accepts_own_work` | `ADMIN_KEY`, `REASON`, `Person`, `decision_task`, `refusal`, `roles`, `signed_in` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_own_work_history.py"]
    n1 --> n0
    click n1 "../modules/test_own_work_history.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Desk](../entities/Desk.md) | 34 | — | One planned task, its owner, a second person and the agents that reach it over one transport. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `desk` | *(async)* `(managed_store, monkeypatch, transport = 'rest')` | `@asynccontextmanager` | — |
| `starts` | *(async)* `(at, task)` | — | — |
| `resumes_finished_work` | *(async)* `(at, task)` | — | — |
| `finishes_work_the_owner_started` | *(async)* `(at, task)` | — | — |
| `reopens_closed_work` | *(async)* `(at, task)` | — | — |
| `reopens_canceled_work_that_had_begun` | *(async)* `(at, task)` | — | — |
| `returns_closed_work_to_wait_for_its_merge` | *(async)* `(at, task)` | — | — |
| `claims_and_releases` | *(async)* `(at, task)` | — | — |
| `starts_a_run` | *(async)* `(at, task)` | — | — |
| `begins_and_gives_up` | *(async)* `(at, task)` | — | — |
| `submits_assigned_work` | *(async)* `(at, task)` | — | — |
| `test_work_an_agent_began_resumed_or_ended_needs_another_reviewer` | *(async)* `(managed_store, monkeypatch, transport, way)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('way', AGENT_WORK, ids=lambda way: way.__name__)` | — |
| `rejects_in_review` | *(async)* `(at, task)` | — | — |
| `accepts_in_review_and_the_owner_reopens` | *(async)* `(at, task)` | — | — |
| `_postpones_and_reactivates` | *(async)* `(at, task)` | — | — |
| `moves_postponed_work_back_into_the_plan` | *(async)* `(at, task)` | — | — |
| `moves_postponed_finished_work_back` | *(async)* `(at, task)` | — | — |
| `cancels_and_reopens_planned_work` | *(async)* `(at, task)` | — | — |
| `test_an_agent_that_reviewed_or_planned_the_work_did_not_execute_it` | *(async)* `(managed_store, monkeypatch, transport, way)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('way', [rejects_in_review, accepts_in_review_and_the_owner_reopens, moves_postponed_work_back_into_the_plan, moves_postponed_finished_work_back, cancels_and_reopens_planned_work], ids=lambda way: way.__name__)` | — |
| `test_a_replacement_does_not_shake_off_an_agents_attempt` | *(async)* `(managed_store, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_chain_of_replacements_that_does_not_end_is_refused` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `the_shared_admin_key_starts` | *(async)* `(at, task)` | — | — |
| `the_shared_admin_key_finishes` | *(async)* `(at, task)` | — | — |
| `the_shared_admin_key_writes_the_evidence` | *(async)* `(at, task)` | — | — |
| `a_local_browser_starts` | *(async)* `(at, task)` | — | — |
| `github_automation_starts` | *(async)* `(at, task)` | — | — |
| `_rewrite_event` | *(async)* `(at, task, **changes)` | — | Turn the last status event into one an older server wrote. |
| `an_old_event_names_nobody` | *(async)* `(at, task)` | — | — |
| `an_event_cannot_be_read` | *(async)* `(at, task)` | — | — |
| `an_import_sets_the_status` | *(async)* `(at, task)` | — | — |
| `a_provenance_record_cannot_be_read` | *(async)* `(at, task)` | — | — |
| `test_a_history_that_does_not_name_signed_in_people_needs_another_reviewer` | *(async)* `(managed_store, monkeypatch, way)` | `@pytest.mark.parametrize('way', [the_shared_admin_key_starts, the_shared_admin_key_finishes, the_shared_admin_key_writes_the_evidence, a_local_browser_starts, github_automation_starts, an_old_event_names_nobody, an_event_cannot_be_read, an_import_sets_the_status, a_provenance_record_cannot_be_read], ids=lambda way: way.__name__)` | — |
| `test_a_present_status_without_an_event_is_a_gap` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `_backlog_restore` | *(async)* `(at, http, snapshot_id)` | — | — |
| `_capture_backlog` | *(async)* `(at)` | — | — |
| `test_a_restored_task_keeps_its_history_while_it_was_never_deleted` | *(async)* `(managed_store, monkeypatch, case)` | `@pytest.mark.parametrize('case', ['people', 'agent-before', 'agent-restores-started-work', 'older-restore'])` | — |
| `_iteration_restore` | *(async)* `(at, name_part)` | — | — |
| `test_restoring_an_iteration_to_planned_work_does_not_take_it_from_the_owner` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_restore_cannot_present_a_state_the_task_never_had` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_deleted_and_restored_task_has_lost_its_history` | *(async)* `(managed_store, monkeypatch, scope)` | `@pytest.mark.parametrize('scope', ['iteration', 'backlog'])` | — |
| `test_every_refusal_names_a_step_that_can_be_carried_out` | *(async)* `(managed_store, monkeypatch, start)` | `@pytest.mark.parametrize('start', ['manual', 'status-control'])` | Follow each step literally, as an agent-free owner meets them, for work started either way. |
| `test_a_replaced_task_points_to_its_replacement_and_not_to_a_reopening_that_is_refused` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_work_an_agent_holds_is_not_sent_to_a_finish_that_is_refused` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_contributor_is_not_told_that_a_person_did_an_agents_work` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_rejection_is_known_by_its_review_record` | *(async)* `(managed_store, monkeypatch)` | — | The same status change without the reviewer's verdict is an agent taking work back. |
