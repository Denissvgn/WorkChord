# test_github_reconciliation Module

**Path:** `backend/tests/test_github_reconciliation.py`

## Description

A task's submitted commit is reconciled with its linked pull request as GitHub shows it now.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.routers.github` | `receive_github_webhook` |
| `app.schemas.external_link` | `ExternalLinkUpdate`, `TaskExternalLinkCreate` |
| `app.schemas.github` | `GitHubStatusAutomationRuleCreate` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService`, `MAX_CATCH_UP_LINKS` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.github_webhook_service` | `GitHubWebhookService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `pull_request_key` |
| `app.utils.time` | `utc_now` |
| `fastapi` | `HTTPException` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `starlette.requests` | `Request` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_github_reconciliation.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_github_reconciliation.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

> All 31 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FakeGitHub](../entities/FakeGitHub.md) | 43 | — | A mutable pull request behind a mock transport; records every request. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `github` | `(monkeypatch)` | `@pytest.fixture` | — |
| `_project` | *(async)* `(db)` | — | — |
| `_delivery` | *(async)* `(db, task_factory, actor_factory, project, *, submitted = SHA_A, pr_url = PR_URL, number = 39)` | — | A task whose run submitted a commit for a pull request linked to it. |
| `_as` | `(db, project, role = 'manager')` | — | — |
| `_events` | *(async)* `(db, task_id, event_type)` | — | — |
| `_merge_rule` | *(async)* `(db, project_id, *, enabled = True)` | — | — |
| `test_webhook_resolves_only_a_matching_project_merge` | *(async)* `(db_session, task_factory, actor_factory, case, expected)` | `@pytest.mark.parametrize(('case', 'expected'), [('matching_merge', 'resolved'), ('legacy_link', 'resolved'), ('unmerged_close', 'active'), ('other_branch', 'active'), ('missing_merge_commit', 'active'), ('other_repository', 'active'), ('other_project', 'active'), ('disabled_rule', 'active'), ('live_execution', 'active'), ('planned', 'planned'), ('blocked', 'active'), ('deferred', 'active'), ('summary', 'active'), ('child_work', 'active'), ('execution_claim', 'active'), ('canceled', 'active')])` | — |
| `test_current_pull_url_representations` | *(async)* `(db_session, task_factory, actor_factory, github, url, historical, metadata, external_key)` | `@pytest.mark.parametrize(('url', 'historical', 'metadata', 'external_key'), [pytest.param(f'{REPO}/pull/40', False, {}, None, id='canonical-generic'), pytest.param('https://github.com:443/example/project/pull/40', False, {}, None, id='explicit-port'), pytest.param(f'{REPO}/pull/40/', False, {}, None, id='trailing-slash'), pytest.param('http://WWW.GitHub.com:80/Example/Project/pull/0040/files?view=1#diff', False, {'github_type': 'issue', 'number': 39}, 'example/project#39', id='http-www-files'), pytest.param('https://github.com/example//project/pull/40', False, {}, None, id='empty-path-segment'), pytest.param(f'{REPO}/pull/40/checks', False, {'github_type': 'commit'}, None, id='checks-tab'), pytest.param(f'{REPO}/pull/40/commits/', False, {}, None, id='commits-tab'), pytest.param(f'{REPO}/pull/040;view', False, {}, None, id='path-parameter'), pytest.param('  HTTPS://GitHub.com/Example/Project/pull/40  ', True, {}, None, id='historical-whitespace'), pytest.param('github.com/Example/Project/pull/40', True, {}, None, id='historical-schemeless')])` | — |
| `test_non_pull_links_cannot_receive_or_block_a_merge` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_pull_delivery_identity_uses_the_base_repository` | *(async)* `(db_session, task_factory, actor_factory, base_repo)` | `@pytest.mark.parametrize('base_repo', ['example/project', 'example/other'], ids=['fork-head', 'wrong-base'])` | — |
| `test_merge_rule_requires_current_evidence_for_each_pull` | *(async)* `(db_session, task_factory, actor_factory, github, state, base, missing_sha, expected)` | `@pytest.mark.parametrize(('state', 'base', 'missing_sha', 'expected'), [pytest.param('open', 'main', False, 'active', id='open-with-provisional-sha'), pytest.param('draft', 'main', False, 'active', id='draft'), pytest.param('closed', 'main', False, 'active', id='closed-unmerged'), pytest.param('merged', 'Main', False, 'active', id='wrong-case'), pytest.param('merged', 'release', False, 'active', id='mixed-branches'), pytest.param('merged', None, False, 'active', id='missing-base'), pytest.param('merged', 'main', True, 'active', id='missing-sha'), pytest.param('merged', 'main', False, 'resolved', id='same-target')])` | — |
| `test_conflicting_merge_commits_for_one_pull_hold_until_catch_up` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_catch_up_records_only_the_current_pull_binding` | *(async)* `(db_session, task_factory, actor_factory, github, monkeypatch, change)` | `@pytest.mark.parametrize('change', ['equivalent', 'retarget', 'provider', 'delete', 'provider-before-fetch'])` | — |
| `test_catch_up_batch_cannot_resolve_past_an_unobserved_pull` | *(async)* `(db_session, task_factory, github)` | — | — |
| `test_merge_evaluation_counts_only_prs_toward_the_limit` | *(async)* `(db_session, task_factory, above_limit)` | `@pytest.mark.parametrize('above_limit', [False, True], ids=['full-set', 'overflow'])` | — |
| `test_final_pull_merge_from_catch_up_resolves_once` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_never_observed_link_shows_its_submission_and_asks_for_catch_up` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_catch_up_shows_an_advanced_head_with_checks_on_that_head` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_failing_and_pending_checks_name_the_worker_or_reviewer` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_an_external_merge_is_recorded_once_and_never_accepts_the_task` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_an_unmerged_closure_is_a_pm_decision` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `_deliver_webhook` | *(async)* `(db, delivery_id, payload)` | — | — |
| `_delivery_payload` | `(action, pull)` | — | — |
| `test_duplicate_and_out_of_order_deliveries_leave_the_newest_state` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_catch_up_recovers_a_merge_whose_event_was_missed_and_keeps_older_review_on_its_commit` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_closure_seen_by_catch_up_and_then_delivered_stays_one_entry` | *(async)* `(db_session, task_factory, actor_factory, github, merged)` | `@pytest.mark.parametrize('merged', [True, False], ids=['merge', 'unmerged-closure'])` | — |
| `test_catch_up_never_reads_a_link_outside_the_callers_teams` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_viewer_reads_the_reconciliation_but_cannot_trigger_catch_up` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_a_replaced_task_points_at_its_successor_and_its_own_pull_request` | *(async)* `(db_session, task_factory, actor_factory, github)` | — | — |
| `test_checks_read_for_an_older_head_are_not_reported_for_the_new_head` | *(async)* `(db_session, task_factory, actor_factory, github, old_checks, old_owner)` | `@pytest.mark.parametrize('old_checks, old_owner', [('failure', 'worker'), ('success', 'pm')])` | — |
| `test_merge_evidence_and_status_roll_back_together` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, github, monkeypatch, observer)` | `@pytest.mark.parametrize('observer', ['catch_up', 'refresh', 'webhook'])` | — |
