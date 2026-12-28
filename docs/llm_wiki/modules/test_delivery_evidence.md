# test_delivery_evidence Module

**Path:** `backend/tests/test_delivery_evidence.py`

## Description

Task reads show only verified, current review and delivery evidence of submitted work.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.authority` | `Authority` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.release` | `Release`, `ReleaseDeployment` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord` |
| `app.schemas.external_link` | `ExternalLinkUpdate` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.delivery_evidence` | `annotate`, `delivery_evidence` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `pull_request_key` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `secrets` | `secrets` |
| `sqlalchemy` | `event`, `select` |
| `tests.test_delivery_merge_gate` | `agent_api` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `MERGE`, `PR_URL`, `REPO`, `SHA_A`, `SHA_B`, `FakeGitHub`, `_deliver_webhook`, `_delivery`, `_delivery_payload`, `_events`, `_merge_rule`, `_project`, `github` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `pair_managed` |
| `tests.test_review_provenance_transports` | `databases` |
| `tests.test_schedule_follows_actual_dates` | `_begin_next`, `_client`, `_seed` |
| `tests.test_start_on_accepted_prerequisite` | `approve` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_evidence.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_delivery_evidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (27) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `pull` | `(head, *, updated = '2026-07-01T10:00:00Z', base = 'main', merged = False, draft = False, closed = False)` | — | — |
| `webhook` | *(async)* `(factory, delivery_id, payload, action = 'synchronize')` | — | — |
| `refresh` | *(async)* `(db, link_id)` | — | — |
| `command` | *(async)* `(client, key, method, path, body, receipt)` | — | — |
| `flatten` | `(rows)` | — | — |
| `shown` | *(async)* `(client, headers, iteration_id, task_id)` | — | The evidence of one task; the detail, the single read and the list must agree. |
| `submission_body` | `(receipt, sha)` | — | — |
| `team` | *(async)* `(factory, scenario, plan = ('work',))` | — | Tasks queued for the worker, a verifier, a dispatching PM, and a linked pull request on the first. |
| `test_the_evidence_follows_review_checks_merge_and_deployment` | *(async)* `(delivery_store, github)` | — | — |
| `deployment` | `(release, revision, decision = 'accepted', *, environment = 'production', at = None, key = None)` | — | — |
| `submitted` | *(async)* `(db, task_factory, actor_factory, **delivery)` | — | Implemented work with a submitted run and a linked pull request under a main-branch merge rule. |
| `evidence_of` | *(async)* `(db, task)` | — | — |
| `observe_by_webhook` | *(async)* `(db, delivery_id, payload)` | — | — |
| `test_the_merge_state_is_bound_to_the_submitted_commit_and_the_target` | *(async)* `(db_session, task_factory, actor_factory, payload, merge, owner)` | `@pytest.mark.parametrize(('payload', 'merge', 'owner'), [(pull(SHA_A), 'open', 'pm'), (pull(SHA_A, draft=True), 'draft', 'worker'), (pull(SHA_A, closed=True), 'closed_unmerged', 'pm'), (pull(SHA_B), 'head_changed', 'pm'), (pull(SHA_B, merged=True), 'head_changed', 'pm'), (pull(SHA_A, merged=True, base='release'), 'wrong_target', 'pm'), (pull(SHA_A, merged=True), 'merged', 'pm')], ids=['open', 'draft', 'closed-unmerged', 'other-head', 'merged-other-head', 'other-target', 'merged'])` | — |
| `test_checks_count_only_for_the_submitted_head_and_a_readable_answer` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_link_metadata_github_never_reported_proves_nothing` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `typed` | `(task_id, number = 39, *, status = 'open', **metadata)` | — | A link as its creator can write it: state, head and checks that GitHub never reported. |
| `claimed_delivery` | *(async)* `(db, task_factory, actor_factory, github, *, others = (40,), status = 'open', **metadata)` | — | Submitted work whose link for the submitted pull request 39 carries typed claims. |
| `catch_up` | *(async)* `(db, task)` | — | — |
| `test_a_link_that_a_catch_up_did_not_apply_vouches_for_nothing` | *(async)* `(db_session, task_factory, actor_factory, github, answer)` | `@pytest.mark.parametrize('answer', ['failed', 'stale'])` | — |
| `test_one_refresh_that_read_no_checks_leaves_typed_checks_unknown` | *(async)* `(db_session, task_factory, actor_factory, github, answer)` | `@pytest.mark.parametrize('answer', ['failed', 'stale', 'no-check-runs'])` | — |
| `test_checks_are_dated_by_the_read_that_stored_them` | *(async)* `(db_session, task_factory, actor_factory, github, monkeypatch)` | — | — |
| `test_a_refresh_records_only_the_links_it_applied` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_an_event_that_does_not_say_what_it_applied_proves_nothing` | *(async)* `(db_session, task_factory, actor_factory, github, recorded)` | `@pytest.mark.parametrize('recorded', [('github_status_refresh', {'external_link_ids': 'all', 'outcome': 'refreshed'}), ('github_status_refresh', {'external_link_id': 'own', 'outcome': 'refreshed'}), ('github_webhook_update', {'external_link_id': 'own', 'delivery_id': 'old', 'webhook_action': 'opened'})], ids=['catch-up', 'refresh', 'webhook'])` | Events recorded by an earlier release list links without saying which answers were stored. |
| `test_typed_values_of_any_shape_read_as_unknown` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_new_link_that_takes_a_deleted_links_id_inherits_no_proof` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_deployment_counts_only_for_the_delivered_commit_in_the_release_environment` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_one_tasks_deployed_commit_does_not_deploy_another` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_closed_work_without_recorded_acceptance_stays_unknown` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_a_canceled_or_superseded_approval_no_longer_counts` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_a_persons_approval_names_no_agent_and_waits_for_the_pm` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_later_evidence_and_withdrawn_or_parent_work_carry_no_submission` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_one_tasks_review_and_pull_request_never_attach_to_another` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_an_actor_that_may_no_longer_verify_makes_the_review_stale` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_equivalent_submissions_from_either_adapter_read_alike` | *(async)* `(delivery_store, monkeypatch, transport, harness)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('harness', [None, 'codex'])` | — |
| `test_only_readers_of_the_project_see_the_evidence` | *(async)* `(managed_store)` | — | — |
| `test_an_agent_without_task_read_access_gets_no_evidence_from_a_write_response` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_list_reads_use_a_constant_number_of_queries` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, monkeypatch)` | `@databases` | — |
