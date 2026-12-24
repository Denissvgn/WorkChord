# test_held_acceptance Module

**Path:** `backend/tests/test_held_acceptance.py`

## Description

A person or an operator records accepted, awaiting merge; the task closes when the merge is verified.

The independent reviewer may accept work whose delivery pull request is not merged yet, and an
operator may with the review override and a written reason. The accept keeps the work Implemented
with a receipt for the exact delivery; the verified merge of that delivery closes it under the
approver's own authority. Work that depends on it starts only once it closed.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.main` | `app` |
| `app.models.agent` | `AgentRun`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.identity` | `Principal`, `WorkspaceMembership` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.task_brief` | `TaskReviewWrite` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_service` | `TaskService` |
| `contextlib` | `asynccontextmanager` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_merge_gate` | `_counts`, `_merged`, `_reviewed_delivery` |
| `tests.test_github_reconciliation` | `REPO`, `SHA_A`, `SHA_B`, `_as`, `_deliver_webhook`, `_delivery_payload` |
| `tests.test_review_provenance_transports` | `databases` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_held_acceptance.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_held_acceptance.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_accept` | `(task, reason = 'Checked the export against the brief')` | — | — |
| `_reviewer` | *(async)* `(db, factory, monkeypatch, name = 'Independent reviewer')` | `@asynccontextmanager` | A trusted-local browser working as a person profile that did not contribute to the work. |
| `_merge` | *(async)* `(db, project, *, head = SHA_A, delivery = 'merged')` | — | — |
| `_event_types` | *(async)* `(db, task_id)` | — | — |
| `test_a_person_accept_on_a_merge_hold_returns_a_receipt_and_closes_when_the_merge_is_verified` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_a_changed_candidate_makes_a_held_acceptance_stale` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_an_operator_holds_only_with_the_override_and_a_written_reason` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory)` | `@databases` | — |
| `test_a_held_acceptance_that_no_longer_passes_review_stays_implemented` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `_operator_hold` | *(async)* `(db, task)` | — | An operator who executed the work holds its acceptance with the override and a written reason. |
| `_refusal` | *(async)* `(db, task_id)` | — | — |
| `_still_held` | *(async)* `(db, task_id, approval_id)` | — | Nothing of the close was written: the task is Implemented and the approval still pending. |
| `test_an_approver_who_lost_the_role_before_the_merge_cannot_close_it` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory)` | `@databases` | — |
| `test_an_unexpected_error_while_closing_writes_nothing_and_the_merge_still_succeeds` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_dependants_treat_a_held_acceptance_as_accepted_only_once_the_merge_is_verified` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
