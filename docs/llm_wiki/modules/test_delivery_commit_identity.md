# test_delivery_commit_identity Module

**Path:** `backend/tests/test_delivery_commit_identity.py`

## Description

A delivery without one full commit can neither hold a usable approval nor close its task.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.models.agent` | `AgentIdempotencyRecord`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.identity` | `Principal`, `WorkspaceMembership` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.refusal_next_steps` | `ReviewRefused`, `next_step_for` |
| `app.schemas.task_brief` | `TaskReviewWrite` |
| `app.services.accepted_prerequisites` | `awaiting_merge_approval`, `awaiting_merge_approvals` |
| `app.services.delivery_evidence` | `delivery_evidence` |
| `app.services.delivery_merge_gate` | `current_submission`, `current_submissions`, `merge_hold`, `submitted_commit` |
| `app.services.execution_planning_window` | `task_context` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.review_workload` | `closure_assignments` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.utils.github_links` | `GitHubLinkError`, `commit_url_sha`, `full_commit_sha`, `parse_github_url`, `pull_request_key` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_merge_gate` | `_merged`, `_observe`, `_reviewed_delivery`, `_verdict`, `agent_api` |
| `tests.test_github_reconciliation` | `MERGE`, `PR_URL`, `REPO`, `SHA_A`, `SHA_B`, `_as`, `_deliver_webhook`, `_delivery`, `_delivery_payload`, `_project`, `github` |
| `tests.test_held_acceptance` | `_accept`, `_merge`, `_reviewer` |
| `tests.test_review_provenance_transports` | `databases` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_commit_identity.py"]
    n1 --> n0
    click n1 "../modules/test_delivery_commit_identity.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (23) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_only_a_full_commit_sha_is_usable` | `(value, expected)` | `@pytest.mark.parametrize(('value', 'expected'), [(SHA_A, SHA_A), (SHA_A.upper(), SHA_A), ('0' * 64, '0' * 64), (None, None), ('', None), (SHA_A[:7], None), (SHA_A + 'a', None), (SHA_A + '\n', None), ('g' * 40, None), (7, None)])` | — |
| `test_one_parser_reads_the_commit_of_a_url` | `(url, expected)` | `@pytest.mark.parametrize(('url', 'expected'), [(COMMIT_A, SHA_A), (f'{REPO}/commit/{SHA_A.upper()}', SHA_A), (f'{COMMIT_A}/', SHA_A), (f'{COMMIT_A}?diff=split#file', SHA_A), (f'{PR_URL}/commits/{SHA_A}', SHA_A), ('https://github.com/fork/project/commit/' + SHA_A, SHA_A), ('https://gitlab.com/example/project/commit/' + SHA_A, None), (f'{COMMIT_A}/checks', None), (PR_URL, None), (f'{REPO}/pull/²', None), *[(url, None) for url, _ in UNIDENTIFIED.values()]])` | — |
| `test_a_url_that_cannot_be_split_is_an_unsupported_link` | `()` | — | — |
| `_run` | *(async)* `(db, task_id)` | — | — |
| `_unidentify` | *(async)* `(db, task_id, commit_url = None, artifacts = None)` | — | — |
| `_resubmit` | *(async)* `(db, task_id, actor_factory, commit_url = COMMIT_A)` | — | — |
| `_approvals` | *(async)* `(db, task_id)` | — | — |
| `_closures` | *(async)* `(db, task_id)` | — | — |
| `_assert_open` | *(async)* `(db, task_id)` | — | — |
| `_stored_approval` | *(async)* `(db, task, *, kind, commit_sha, pr_url = PR_URL, assignment_id = None)` | — | A pending approval as an earlier server stored it. |
| `test_a_verifier_pass_is_refused_until_the_work_names_its_commit` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_verifier_can_still_request_changes_without_a_commit` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_no_accept_is_recorded_for_a_submission_without_one_commit` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, commit_url, artifacts)` | `@unidentified` | — |
| `test_an_operator_override_cannot_hold_an_unidentified_delivery` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory)` | `@databases` | — |
| `test_a_stored_approval_without_a_commit_is_stale_everywhere_and_closes_nothing` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, kind, commit_sha)` | `@databases`, `@pytest.mark.parametrize('kind', ['agent', 'person', 'operator'])`, `@pytest.mark.parametrize('commit_sha', [None, '', SHA_A[:12]], ids=['missing', 'empty', 'short'])` | — |
| `test_a_replayed_verdict_without_a_commit_closes_nothing_and_adds_no_approval` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_an_approval_that_names_no_pull_request_never_matches_work_without_one` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | — | — |
| `test_a_new_accept_after_resubmission_replaces_an_unidentified_approval_and_closes_once` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_an_accept_after_the_merge_does_not_redeem_an_unidentified_approval` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_a_single_artifact_commit_is_approved_and_closes_once` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, artifacts)` | `@databases`, `@pytest.mark.parametrize('artifacts', [[f'{REPO}/commit/{SHA_A}'], [COMMIT_A, f'{REPO}/commit/{SHA_A.upper()}/', PR_URL, 'https://example.com/report']], ids=['one', 'spellings-of-one'])` | — |
| `test_an_approved_single_artifact_stays_held_on_another_head_or_branch` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, head, base, expected)` | `@pytest.mark.parametrize(('head', 'base', 'expected'), [(SHA_B, 'main', 'stale_head'), (SHA_A, 'release', 'wrong_target'), (None, 'main', 'stale_head'), (SHA_A[:12], 'main', 'stale_head')])` | — |
| `test_a_merge_observation_without_a_full_merge_commit_confirms_nothing` | *(async)* `(db_session, task_factory, actor_factory, merge_sha)` | `@pytest.mark.parametrize('merge_sha', [None, '', MERGE[:12], 'main'])` | — |
| `test_a_commit_of_another_repository_never_confirms_a_different_head` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_work_without_a_pull_request_needs_no_commit_to_be_accepted` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, reviewer, commit_url)` | `@databases`, `@pytest.mark.parametrize('reviewer', ['agent', 'person'])`, `@pytest.mark.parametrize('commit_url', [None, f'{REPO}/commit/{SHA_A[:12]}'], ids=['no-commit', 'short-commit'])` | — |
| `test_work_without_any_run_is_accepted_as_before` | *(async)* `(db_session, db_session_factory, task_factory, monkeypatch)` | — | — |
| `test_racing_merge_observations_close_an_identified_delivery_once_and_no_other` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, identified)` | `@databases`, `@pytest.mark.parametrize('identified', [True, False], ids=['identified', 'unidentified'])` | — |
| `test_a_catch_up_closes_from_an_identified_approval_only` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, github)` | — | — |
