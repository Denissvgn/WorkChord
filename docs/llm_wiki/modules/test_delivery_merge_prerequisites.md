# test_delivery_merge_prerequisites Module

**Path:** `backend/tests/test_delivery_merge_prerequisites.py`

## Description

A delivery prerequisite can require accepted code merged on a named branch; the hold names who acts next.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.commands` | `command_transaction` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.schemas.external_link` | `ExternalLinkUpdate` |
| `app.schemas.request_source` | `RequestSourceCreate`, `RequestSourceLinkCreateRequest` |
| `app.schemas.task_brief` | `BriefWrite`, `TaskBrief` |
| `app.schemas.task_domain` | `TaskActionRequest` |
| `app.services.agent_service` | `AgentService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.external_link_service` | `ExternalLinkService`, `ExternalLinkValidationError` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.release_service` | `ReleaseService` |
| `app.services.request_source_service` | `RequestSourceService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_context_revision_service` | `reserve_task_context_revision` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `app.services.task_review_projection` | `current_verdict` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `parse_github_url` |
| `app.utils.time` | `utc_now` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm.attributes` | `set_committed_value` |
| `tests.test_acceptance_attribution` | `historical_acceptance` |
| `tests.test_delivery_dependencies` | `pair` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `_deliver_webhook`, `github` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_merge_prerequisites.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_delivery_merge_prerequisites.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (30) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 32 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `observe` | *(async)* `(db, task, number, *, status, base = 'main', merge = True)` | — | — |
| `accept` | *(async)* `(db, task)` | — | — |
| `hold` | *(async)* `(db, task_id)` | — | — |
| `test_implemented_prerequisite_with_open_pull_request_holds_with_reviewer` | *(async)* `(delivery_store)` | — | — |
| `test_accepted_prerequisite_absent_from_target_holds_with_pm` | *(async)* `(delivery_store)` | — | — |
| `test_verified_merge_on_target_releases_the_hold_and_ordinary_edges_are_unchanged` | *(async)* `(delivery_store)` | — | — |
| `test_merge_without_acceptance_never_releases_and_branch_is_validated` | *(async)* `(delivery_store)` | — | — |
| `test_pipeline_shows_the_hold_on_the_waiting_task` | *(async)* `(delivery_store)` | — | — |
| `test_merged_pull_request_without_a_recorded_base_branch_asks_for_catch_up` | *(async)* `(delivery_store)` | — | — |
| `test_merged_without_a_merge_commit_on_the_target_is_not_confirmed` | *(async)* `(delivery_store)` | — | — |
| `test_canceled_prerequisite_is_replaced_by_the_pm` | *(async)* `(delivery_store)` | — | — |
| `test_closed_prerequisite_with_stale_acceptance_is_reopened_by_the_pm` | *(async)* `(delivery_store)` | — | — |
| `test_the_reopen_step_for_stale_acceptance_names_the_task_command` | *(async)* `(delivery_store, branch)` | `@pytest.mark.parametrize('branch', [None, 'main'])` | PUT /tasks/{id}/status cannot leave closed; the hold names the reopen command, which works as given. |
| `follow_reopen` | *(async)* `(db, task_id, step)` | — | — |
| `unlinked_accepted_submission` | *(async)* `(db, scenario, pr_url, linked = ())` | — | A closed task accepted on a submitted commit whose pull request was never linked. |
| `test_linking_the_accepted_pull_request_after_closure_keeps_acceptance` | *(async)* `(delivery_store, github, submitted_pr, edit_only)` | `@pytest.mark.parametrize('submitted_pr', [True, False], ids=['names_pull_request', 'commit_only'])`, `@pytest.mark.parametrize('edit_only', [False, True], ids=['local', 'edit_only_agent'])` | — |
| `test_a_linked_pull_request_with_other_code_makes_acceptance_stale_when_observed` | *(async)* `(delivery_store, github)` | — | — |
| `test_linking_a_pull_request_the_accepted_evidence_does_not_name_makes_acceptance_stale` | *(async)* `(delivery_store, case)` | `@pytest.mark.parametrize('case', ['no_submission', 'commit_only_with_another_link', 'other_pull_request', 'commit_only_other_repository'])` | — |
| `test_a_commit_only_submission_pairs_with_the_only_pull_request_of_its_repository` | *(async)* `(delivery_store)` | — | — |
| `test_a_resolved_or_canceled_prerequisite_hold_names_its_owner_without_a_reopen_command` | *(async)* `(delivery_store, status)` | `@pytest.mark.parametrize('status', ['resolved', 'canceled'])` | — |
| `accepted_with_pull_request` | *(async)* `(db, scenario)` | — | An accepted, closed prerequisite whose run submitted a commit for its one pull request. |
| `record_merge` | *(async)* `(db, observer, github, task_id, head)` | — | — |
| `preserved_events` | *(async)* `(db, task_id)` | — | — |
| `test_url_only_second_pull_request_makes_an_unscoped_submission_ambiguous` | *(async)* `(delivery_store, github)` | — | — |
| `test_an_observed_merge_keeps_acceptance_and_releases_the_dependent` | *(async)* `(delivery_store, github, observer)` | `@pytest.mark.parametrize('observer', ['catch_up', 'webhook'])` | — |
| `test_a_head_pushed_after_acceptance_makes_acceptance_stale` | *(async)* `(delivery_store, github, observer)` | `@pytest.mark.parametrize('observer', ['catch_up', 'webhook'])` | — |
| `test_first_observation_of_the_reviewed_candidate` | *(async)* `(delivery_store, github, observer, assigned, observed)` | `@pytest.mark.parametrize(('observer', 'assigned'), [('catch_up', True), ('webhook', True), ('refresh', True), ('refresh', False)])`, `@pytest.mark.parametrize('observed', [SUBMITTED, PUSHED_AFTER_ACCEPTANCE, None])` | — |
| `test_first_observation_without_a_reviewed_commit_does_not_keep_acceptance` | *(async)* `(delivery_store, github)` | — | With no submitted commit and no recorded head, nothing shows the observed code was reviewed. |
| `test_assigned_review_checks_secondary_merge_against_its_submission` | *(async)* `(delivery_store, github, matches, legacy_link, mixed_progress)` | `@pytest.mark.parametrize('matches', [True, False], ids=['submitted', 'cached'])`, `@pytest.mark.parametrize('legacy_link,mixed_progress', [(False, False), (True, False), (False, True), (True, True)])` | — |
| `test_other_context_changes_still_make_acceptance_stale` | *(async)* `(delivery_store, change)` | `@pytest.mark.parametrize('change', ['github_link', 'request_source'])` | — |
| `test_a_brief_change_still_makes_acceptance_stale` | *(async)* `(delivery_store)` | — | — |
| `test_an_observation_without_a_head_makes_acceptance_stale` | *(async)* `(delivery_store, github, observer)` | `@pytest.mark.parametrize('observer', ['catch_up', 'webhook'])` | — |
| `test_a_recorded_provider_error_keeps_acceptance` | *(async)* `(delivery_store, github, monkeypatch)` | — | — |
| `before_task_lock` | `(monkeypatch, waiting_session, other_write)` | — | Commit a second session after target discovery and before the waiting command locks. |
| `test_provider_observation_rechecks_retargeted_link` | *(async)* `(delivery_store, github, monkeypatch, observer)` | `@pytest.mark.parametrize('observer', ['webhook', 'stale_webhook', 'refresh', 'failed_refresh', 'catch_up'])` | — |
| `test_failed_refresh_preserves_overlapping_webhook_metadata` | *(async)* `(delivery_store, github, monkeypatch, head)` | `@pytest.mark.parametrize('head', [SUBMITTED, PUSHED_AFTER_ACCEPTANCE])` | — |
| `edit_only_agent` | `(db, project_id)` | — | A PM agent that may edit planning but holds no work:execute scope. |
| `preserve` | *(async)* `(db, task_id)` | — | — |
| `test_an_edit_only_agent_carries_acceptance_only_through_a_preserving_observation` | *(async)* `(delivery_store)` | — | — |
| `test_an_edit_only_agent_cannot_refresh_a_stale_acceptance_by_hand` | *(async)* `(delivery_store)` | — | — |
| `test_a_preserving_observation_grants_no_other_acceptance_value` | *(async)* `(delivery_store, offset)` | `@pytest.mark.parametrize('offset', [5, None, -2], ids=['ahead', 'cleared', 'behind'])` | — |
| `test_a_preserving_observation_authorizes_one_flush` | *(async)* `(delivery_store)` | — | — |
| `test_undoing_a_preserved_acceptance_leaves_it_stale` | *(async)* `(delivery_store)` | — | version - 1 is the acceptance before the reservation: no grant is used and acceptance is stale. |
| `test_a_preserving_observation_grants_nothing_from_another_previous_acceptance` | *(async)* `(delivery_store)` | — | — |
