# test_closed_acceptance_record Module

**Path:** `backend/tests/test_closed_acceptance_record.py`

## Description

Closing records acceptance, and an acceptance given for closed work can still be recorded.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `TaskEvent` |
| `app.models.github` | `GitHubStatusAutomationRule` |
| `app.models.identity` | `CommandAudit`, `ProjectMembership`, `WorkspaceAuthorityState`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.services.github_status_automation_service` | `RULE_CANNOT_CLOSE_MESSAGE`, `GitHubStatusAutomationService` |
| `app.services.language_service` | `backend_error_message` |
| `app.services.task_status_service` | `CLOSE_NEEDS_REVIEW_MESSAGE` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_closed_acceptance_record.py"]
    n1 --> n0
    click n1 "../modules/test_closed_acceptance_record.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `person` | `(managed_store, index, **headers)` | — | — |
| `closed_without_acceptance` | *(async)* `(managed_store, *, reviewer_role = 'reviewer')` | — | A task closed the old way (no acceptance) in a release, and the second person as the project's reviewer. |
| `body_for` | *(async)* `(factory, task_id, **changes)` | — | — |
| `test_recording_acceptance_on_closed_work_counts_it_everywhere` | *(async)* `(managed_store)` | — | — |
| `test_recording_acceptance_is_refused_without_evidence_open_work_or_authority` | *(async)* `(managed_store)` | — | — |
| `test_reviewer_who_did_the_work_cannot_record_its_acceptance` | *(async)* `(managed_store)` | — | — |
| `test_under_the_publisher_policy_only_an_owner_records_it_as_an_override` | *(async)* `(managed_store)` | — | — |
| `test_status_route_refuses_a_plain_close_and_closes_as_a_review_with_evidence` | *(async)* `(managed_store)` | — | — |
| `test_the_refusal_names_the_review_route_in_russian` | `()` | — | — |
| `test_an_operator_key_records_it_with_an_accountable_override` | *(async)* `(managed_store)` | — | — |
| `test_batch_and_bulk_status_changes_refuse_a_plain_close` | *(async)* `(managed_store, path)` | `@pytest.mark.parametrize('path', ['batch-update', 'bulk-operations'])` | — |
| `test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply` | *(async)* `(managed_store)` | — | — |
