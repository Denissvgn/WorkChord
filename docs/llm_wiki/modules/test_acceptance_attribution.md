# test_acceptance_attribution Module

**Path:** `backend/tests/test_acceptance_attribution.py`

## Description

Every acceptance records who accepted it, so the work reads as accepted everywhere.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError`, `AuthorityError` |
| `app.models.agent` | `TaskEvent` |
| `app.models.identity` | `IdentitySubject`, `Principal`, `PrincipalProfileLink` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.task` | `TaskCreate` |
| `app.schemas.task_brief` | `TaskReviewWrite`, `BriefCriterion`, `TaskBrief` |
| `app.schemas.task_domain` | `TaskActionRequest` |
| `app.services.delivery_metrics_service` | `DeliveryMetricsService` |
| `app.services.identity_service` | `LOCAL_PROFILE_ISSUER`, `acting_principal_id` |
| `app.services.release_service` | `ReleaseService`, `ReleaseService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `app.services.task_review_projection` | `current_verdict`, `acting_reviewer_contributed`, `current_verdict` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `aggregate_metrics`, `task_signals` |
| `app.utils.time` | `utc_now` |
| `json` | `json` |
| `pytest` | `pytest` |
| `secrets` | `secrets` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_prerequisite_tools` | `_agent` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client` |
| `tests.test_release_review_verdicts` | `check_task_and_release` |
| `tests.test_task_domain` | `human_context` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_acceptance_attribution.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_acceptance_attribution.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (6) |
| Outbound | `backend` (24) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `resolved_work` | *(async)* `(db, authority, project_id, owner_profile_id, title = 'Reviewed delivery')` | — | A resolved leaf task, executed under the given authority. |
| `accept` | `(task)` | — | — |
| `historical_acceptance` | *(async)* `(db, task, principal_id)` | — | — |
| `test_local_person_acceptance_records_the_acceptor_and_reads_accepted` | *(async)* `(delivery_store)` | — | — |
| `test_local_executor_identity_on_review_and_release` | *(async)* `(delivery_store, historical)` | `@pytest.mark.parametrize('historical', [False, True])` | — |
| `test_selected_profile_and_linked_account_share_review_identity` | *(async)* `(delivery_store)` | — | — |
| `test_historical_progress_attribution_uses_the_matching_audit_event` | *(async)* `(delivery_store, retained_self_review)` | `@pytest.mark.parametrize('retained_self_review', [False, True])` | — |
| `test_signed_in_acceptance_records_the_signed_in_person` | *(async)* `(delivery_store)` | — | — |
| `test_operator_acceptance_records_the_operator_only_with_an_accountable_override` | *(async)* `(delivery_store, override)` | `@pytest.mark.parametrize('override', [True, False])` | — |
| `test_manual_handoff_and_reopened_work` | *(async)* `(delivery_store, monkeypatch, retained, start_identity)` | `@pytest.mark.parametrize('retained', [False, True], ids=['new-review', 'retained-review'])`, `@pytest.mark.parametrize('start_identity', ['account', 'local-profile'])` | — |
