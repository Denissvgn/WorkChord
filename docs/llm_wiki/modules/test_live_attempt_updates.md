# test_live_attempt_updates Module

**Path:** `backend/tests/test_live_attempt_updates.py`

## Description

A begun attempt stays valid across recorded updates of its linked pull request, and across nothing else.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentIdempotencyRecord`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.capacity` | `PlanningState` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.github` | `GitHubStatusAutomationRule` |
| `app.models.task` | `Task` |
| `app.schemas.external_link` | `ExternalLinkUpdate` |
| `app.schemas.task` | `TaskUpdate` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.services` | `live_attempt` |
| `app.services.delivery_evidence` | `delivery_evidence` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_status_service` | `FetchedPullRequest`, `GitHubStatusService` |
| `app.services.review_provenance` | `_submission_candidate` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `parse_github_url` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `contextlib` | `asynccontextmanager` |
| `contextvars` | `ContextVar` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `delete`, `event`, `func`, `select`, `update` |
| `sqlalchemy.util` | `await_only` |
| `tests` | `test_team_pm_dispatch` |
| `tests.test_github_reconciliation` | `FakeGitHub`, `_deliver_webhook`, `_delivery_payload` |
| `tests.test_planning_only_edit_fence` | `BEGIN`, `DISPATCH`, `RECOVERY`, `RENEW`, `SUBMIT`, `VERDICT`, `WORK`, `dispatch_and_begin`, `team_scope` |
| `tests.test_review_provenance_transports` | `databases`, `fence` |
| `tests.test_team_pm_recovery` | `recovery_api` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_live_attempt_updates.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_live_attempt_updates.md"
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

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Attempt](../entities/test_live_attempt_updates_Attempt.md) | 62 | — | One attempt in a managed project with strict review, and the ways its task can change. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `started` | *(async)* `(db, factory, task_factory, team_member_factory, monkeypatch, transport = 'rest', *, rework = True, linked = None, brief = None, recorded = None, state = 'open')` | `@asynccontextmanager` | — |
| `attempt` | `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch)` | `@pytest.fixture` | — |
| `test_rework_continues_after_pull_request_updates` | *(async)* `(attempt, transport, when)` | `@databases`, `@transports`, `@pytest.mark.parametrize('when', ['before_renewal', 'before_submission', 'several'])` | — |
| `test_only_a_version_since_the_last_receipt_is_accepted` | *(async)* `(attempt)` | `@databases` | — |
| `change_title` | *(async)* `(work, session)` | — | — |
| `change_priority` | *(async)* `(work, session)` | — | — |
| `change_brief` | *(async)* `(work, session)` | — | — |
| `create_link` | *(async)* `(work, session)` | — | — |
| `update_link` | *(async)* `(work, session)` | — | — |
| `delete_link` | *(async)* `(work, session)` | — | — |
| `unexplained` | *(async)* `(work, session)` | — | — |
| `test_every_other_change_still_stops_the_attempt` | *(async)* `(attempt, change, mixed)` | `@databases`, `@pytest.mark.parametrize('mixed', [False, True], ids=['alone', 'mixed'])`, `@pytest.mark.parametrize('change', CHANGES, ids=lambda change: change.__name__)` | — |
| `test_a_change_that_shares_its_version_with_an_update_stops_the_attempt` | *(async)* `(attempt, change)` | `@databases`, `@pytest.mark.parametrize('change', [change_title, change_priority, change_brief, create_link, update_link], ids=lambda change: change.__name__)` | — |
| `observed` | `(link, payload)` | — | — |
| `resolve_merged_work` | *(async)* `(work, event = 'github_pr_merged')` | — | — |
| `test_a_prerequisite_changed_by_the_same_delivery_stops_the_attempt` | *(async)* `(attempt, depends)` | `@databases`, `@pytest.mark.parametrize('depends', [True, False], ids=['prerequisite', 'unrelated'])` | One merged pull request can finish a task's prerequisite and update the task itself. |
| `test_only_the_servers_own_complete_record_counts` | *(async)* `(attempt, damage)` | `@databases`, `@pytest.mark.parametrize('damage', ['missing', 'unreadable', 'repeated', 'agent', 'person', 'other_link', 'nothing_applied', 'other_action', 'other_kind'])` | — |
| `test_an_agent_cannot_record_an_update_itself` | *(async)* `(attempt)` | `@databases` | — |
| `test_an_attempt_without_its_receipt_stops` | *(async)* `(attempt)` | `@databases` | — |
| `test_an_assignment_moved_without_a_receipt_stops` | *(async)* `(attempt)` | `@databases` | The scope that the worker received belongs to one version; a later version proves nothing about it. |
| `test_submission_names_the_current_head` | *(async)* `(attempt, transport, renewed)` | `@databases`, `@transports`, `@pytest.mark.parametrize('renewed', [False, True], ids=['same_version', 'after_renewal'])` | — |
| `test_submission_without_an_update_since_begin_is_unchanged` | *(async)* `(attempt, values)` | `@databases`, `@pytest.mark.parametrize('values', [{}, {'pr_url': f'{REPO}/pull/9999'}, {'pr_url': None}, {'commit_url': None}, {'commit_url': None, 'commit_urls': [f'{REPO}/commit/{OLD}', f'{REPO}/commit/{NEW}']}], ids=['old_head', 'unlinked', 'no_pull_request', 'no_commit', 'several_commits'])` | — |
| `test_the_head_commit_is_read_as_for_the_review_candidate` | *(async)* `(values)` | `@pytest.mark.parametrize('values', [{'commit_url': f'{REPO}/commit/{NEW}'}, {'commit_url': f'{REPO}/commit/{NEW}', 'commit_urls': [f'{REPO}/commit/{OLD}', f'{REPO}/commit/{NEW}']}, {'commit_url': f'{REPO}/commit/{NEW}', 'artifact_links': [f'{REPO}/commit/{OLD}']}, {'commit_urls': [f'{REPO}/commit/{NEW}']}, {'artifact_links': [f'{REPO}/commit/{NEW}']}, {'commit_urls': [f'{REPO}/commit/{NEW}'], 'artifact_links': [f'{REPO}/commit/{NEW}']}, {'commit_urls': [f'{REPO}/commit/{OLD}', f'{REPO}/commit/{NEW}']}, {'commit_urls': [f'{REPO}/commit/{NEW}'], 'artifact_links': [f'{REPO}/commit/{OLD}']}, {'artifact_links': [f'{REPO}/commit/{NEW}', f'{FORK}/commit/{NEW}']}, {'commit_url': f'{REPO}/tree/main', 'commit_urls': [f'{REPO}/commit/{NEW}']}, {'commit_url': f'{REPO}/commit/abc1234', 'commit_urls': [f'{REPO}/commit/{NEW}']}, {'commit_url': f'{PULL}/commits/{NEW}'}, {}])` | — |
| `test_every_task_column_is_compared_or_left_out_for_a_reason` | `()` | — | — |
| `test_other_worker_commands_continue_after_an_update` | *(async)* `(attempt, transport, command)` | `@databases`, `@transports`, `@pytest.mark.parametrize('command', ['failed', 'canceled', 'checkpoint', 'discovery'])` | — |
| `test_an_ended_attempt_stays_ended_after_an_update` | *(async)* `(attempt, ended)` | `@databases`, `@pytest.mark.parametrize('ended', ['expired', 'canceled'])` | — |
| `test_a_lost_reply_is_repeated_after_an_update` | *(async)* `(attempt)` | `@databases` | — |
| `test_an_attempt_holds_a_bounded_number_of_updates` | *(async)* `(attempt, monkeypatch)` | `@databases` | — |
| `test_a_head_updated_long_ago_is_still_compared` | *(async)* `(attempt, monkeypatch)` | `@databases` | — |
| `test_a_finished_pull_request_does_not_end_the_attempt` | *(async)* `(attempt, outcome)` | `@databases`, `@pytest.mark.parametrize('outcome', ['merged', 'closed'])` | — |
| `test_a_status_rule_that_an_update_triggers_ends_the_attempt` | *(async)* `(attempt)` | `@databases` | — |
| `test_two_pull_requests_updated_in_one_read` | *(async)* `(attempt)` | `@databases` | — |
| `accepted_commits` | `(named, state)` | — | The decided table. Everything it does not list is refused. |
| `test_what_a_submission_may_name_after_an_update` | *(async)* `(attempt, transport, named, state, accepted)` | `@databases`, `@transports`, `@pytest.mark.parametrize(('named', 'state', 'accepted'), TABLE)` | — |
| `test_a_head_of_another_linked_pull_request_is_refused` | *(async)* `(attempt)` | `@databases` | — |
| `test_a_finished_pull_request_that_was_not_updated_still_needs_its_head` | *(async)* `(attempt, transport, state)` | `@databases`, `@transports`, `@pytest.mark.parametrize('state', [MERGED, CLOSED])` | — |
| `test_a_closed_pull_request_may_be_mentioned` | *(async)* `(attempt)` | `@databases` | — |
| `test_a_reopened_or_draft_pull_request_is_open` | *(async)* `(attempt)` | `@databases` | — |
| `test_a_missing_head_is_read_and_the_same_attempt_goes_on` | *(async)* `(attempt, transport, read, monkeypatch)` | `@databases`, `@transports`, `@pytest.mark.parametrize('read', ['webhook', 'catch_up'])` | — |
| `_with` | `(fake)` | — | — |
| `test_one_failed_read_in_a_refresh_stops_the_attempt` | *(async)* `(attempt, transport, failing, reverse)` | `@databases`, `@transports`, `@pytest.mark.parametrize('reverse', [False, True], ids=['first_read_first', 'last_read_first'])`, `@pytest.mark.parametrize('failing', [39, 40])` | — |
| `test_a_stale_read_in_a_refresh_changes_nothing` | *(async)* `(attempt, transport, result)` | `@databases`, `@transports`, `@pytest.mark.parametrize('result', ['stale', 'unrecorded', 'failed_too'])` | — |
| `test_a_failed_read_or_a_moved_pull_request_is_not_an_update` | *(async)* `(attempt)` | `@databases` | — |
| `test_a_refresh_by_a_person_records_what_the_server_read` | *(async)* `(attempt)` | `@databases` | — |
| `test_the_first_attempt_follows_the_same_rule` | *(async)* `(attempt, linked)` | `@databases`, `@pytest.mark.parametrize('linked', [39, None], ids=['linked_before', 'linked_during'])` | — |
| `test_criterion_progress_is_submitted_after_an_update` | *(async)* `(attempt, transport)` | `@databases`, `@transports` | — |
| `test_a_queued_assignment_and_a_review_keep_the_exact_version` | *(async)* `(attempt)` | `@databases` | — |
| `test_concurrent_changes_have_one_result` | *(async)* `(attempt, command, rival, monkeypatch)` | `@databases`, `@pytest.mark.parametrize('command', ['renew', 'submit'])`, `@pytest.mark.parametrize('rival', ['update', 'two_updates', 'brief'])` | — |
| `test_the_brief_route_and_a_worker_command_in_either_order` | *(async)* `(attempt, first, command, planning, monkeypatch)` | `@databases`, `@pytest.mark.parametrize('planning', ['planning_row', 'new_database'])`, `@pytest.mark.parametrize('command', ['renew', 'submit'])`, `@pytest.mark.parametrize('first', ['brief', 'command'])` | The second request asks for the planning lock while the first one holds it and has not locked the task. |
| `_first_then_second` | *(async)* `(work, requests)` | — | Send two requests so that the first has the planning lock when the second one asks for it. |
| `_assert_one_result` | *(async)* `(work, command, payload, answer, brief, before, *, deliveries)` | — | One of the worker command and the brief change is applied; the other is refused and leaves nothing. |
| `_worker_command` | `(work, command)` | — | — |
| `_client` | `()` | — | — |
| `_put_brief` | *(async)* `(work, version)` | — | An operator changes the brief through the route that people use. |
| `_post` | *(async)* `(work, path, payload, key)` | — | — |
