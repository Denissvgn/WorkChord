# test_owner_accepts_own_work Module

**Path:** `backend/tests/test_owner_accepts_own_work.py`

## Description

An owner closes work they did by hand themselves, and nobody comes closer to accepting an agent's work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `Authority` |
| `app.commands` | `command_transaction` |
| `app.mcp_server` | `mcp` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.autonomy` | `AgentWorkPackage` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_brief` | `TaskReviewRecord`, `TaskProgressRecord` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.services` | `delivery_merge_gate` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.identity_service` | `digest` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.utils.time` | `utc_now` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select`, `update` |
| `tests.test_agent_admin_session` | `create_agent`, `csrf_of`, `open_session` |
| `tests.test_delivery_merge_gate` | `agent_api` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `pair_managed` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_owner_accepts_own_work.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_owner_accepts_own_work.md"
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
| python | 2 | 1 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Person](../entities/Person.md) | 35 | — | A signed-in person working on tasks through the public routes. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `signed_in` | `(managed_store, index = 0, **headers)` | — | — |
| `refusal` | `(response, status, code, step)` | — | — |
| `decision_task` | *(async)* `(factory, scenario, *, title = 'Decide how the report works', **fields)` | — | — |
| `roles` | *(async)* `(managed_store, first = 'owner', second = None)` | — | Give the first person a workspace role, and the second one a workspace role or review rights in the project. |
| `still_open` | *(async)* `(factory, task_id)` | — | — |
| `test_an_owner_closes_their_own_decision_task_and_it_never_reads_as_a_review` | *(async)* `(managed_store, role)` | `@pytest.mark.parametrize('role', ['owner', 'operator'])` | — |
| `test_work_finished_with_the_status_control_is_own_work_too` | *(async)* `(managed_store)` | — | — |
| `test_the_refused_review_and_the_owner_acceptance_no_longer_point_at_each_other` | *(async)* `(managed_store)` | — | — |
| `test_missing_evidence_and_an_empty_reason_are_refused_with_a_step_that_works` | *(async)* `(managed_store)` | — | — |
| `test_blocked_and_canceled_own_work_names_the_step_that_leads_to_acceptance` | *(async)* `(managed_store)` | — | — |
| `test_an_unfinished_prerequisite_and_a_pending_merge_still_hold_own_work` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_summary_is_never_accepted_as_own_work` | *(async)* `(managed_store)` | — | — |
| `test_other_work_keeps_its_ordinary_review` | *(async)* `(managed_store)` | — | — |
| `test_one_agent_attempt_keeps_the_independent_review_for_good` | *(async)* `(managed_store, trace)` | `@pytest.mark.parametrize('trace', AGENT_TRACES)` | — |
| `test_evidence_an_agent_wrote_stays_agent_work_after_the_owner_replaces_it` | *(async)* `(managed_store)` | — | — |
| `test_an_offered_assignment_that_never_began_and_a_review_assignment_are_not_agent_work` | *(async)* `(managed_store, state)` | `@pytest.mark.parametrize('state', ['queued', 'cancelled'])` | — |
| `test_an_agent_that_only_planned_the_decisions_does_not_stand_in_the_owners_way` | *(async)* `(managed_store)` | — | — |
| `test_people_without_owner_rights_and_read_only_sessions_cannot_use_it` | *(async)* `(managed_store)` | — | — |
| `test_no_agent_or_shared_key_comes_closer_to_accepting_work` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_a_trusted_local_browser_without_a_signed_in_person_cannot_use_it` | *(async)* `(delivery_store, profile)` | `@pytest.mark.parametrize('profile', [False, True], ids=['without-a-profile', 'with-a-profile'])` | — |
| `test_the_policy_keeps_its_own_rule_for_self_executed_work` | *(async)* `(managed_store)` | — | — |
| `test_the_grant_covers_one_task_at_one_revision_and_only_its_acceptance` | *(async)* `(managed_store)` | — | — |
