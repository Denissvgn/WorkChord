# test_delivery_merge_gate Module

**Path:** `backend/tests/test_delivery_merge_gate.py`

## Description

Work delivered through a pull request stays Implemented until WorkChord verifies the merge.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database`, `mcp_server` |
| `app.agent_contract` | `MERGE_APPROVAL_RECEIPT_FEATURE`, `agent_contract_features` |
| `app.authority` | `internal_authority` |
| `app.main` | `app` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.models.team_member` | `TeamMemberProfile`, `TeamMemberProfile` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.services.agent_service` | `hash_api_key`, `AgentService` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.release_service` | `ReleaseService` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `contextlib` | `asynccontextmanager`, `nullcontext` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `secrets` | `secrets` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `MERGE`, `PR_URL`, `REPO`, `SHA_A`, `SHA_B`, `FakeGitHub`, `_as`, `_deliver_webhook`, `_delivery`, `_delivery_payload`, `_merge_rule`, `_project`, `github` |
| `tests.test_managed_authority` | `managed_store` |
| `tests.test_owner_override_acceptance` | `acceptance_body`, `owner_client`, `policy_scope` |
| `tests.test_review_provenance_transports` | `databases` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_merge_gate.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_delivery_merge_gate.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (26) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 34 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_merged` | `(head = SHA_A, base = 'main')` | — | — |
| `_observe` | `(link, status, *, head = SHA_A, base = 'main', proof = True)` | — | Record what the provider showed for a link, as a refresh would. |
| `test_the_hold_names_each_unverified_delivery_state` | *(async)* `(db_session, task_factory, actor_factory, status, head, base, proof, rule, expected)` | `@pytest.mark.parametrize(('status', 'head', 'base', 'proof', 'rule', 'expected'), [(None, SHA_A, 'main', False, True, 'unconfirmed'), ('open', SHA_A, 'main', False, True, 'open'), ('draft', SHA_A, 'main', False, True, 'draft'), ('closed', SHA_A, 'main', False, True, 'closed_unmerged'), ('merged', SHA_A, 'main', False, True, 'unconfirmed'), ('merged', SHA_A, 'release', True, True, 'wrong_target'), ('merged', SHA_B, 'main', True, True, 'stale_head'), ('merged', SHA_A, 'main', True, True, None), ('merged', SHA_A, 'release', True, False, None)], ids=['unobserved', 'open', 'draft', 'closed-unmerged', 'merged-unconfirmed', 'wrong-target', 'stale-head', 'verified', 'no-project-target'])` | — |
| `test_work_without_a_pull_request_needs_no_merge` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_a_link_or_an_older_submission_never_holds_work_delivered_without_a_pull_request` | *(async)* `(db_session, task_factory, actor_factory, history)` | `@pytest.mark.parametrize('history', ['link-only', 'newest-run-without-pull'])` | — |
| `test_a_merge_of_a_submission_without_its_commit_stays_unconfirmed` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_a_bulk_close_reports_the_hold_for_each_task` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, monkeypatch)` | `@databases` | — |
| `test_the_submitted_pull_request_is_the_delivery_and_must_be_linked` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `agent_api` | *(async)* `(transport, factory, monkeypatch)` | `@asynccontextmanager` | Call an agent command through REST or MCP; a refusal returns its error text. |
| `_reviewed_delivery` | *(async)* `(db, task_factory, actor_factory, profile_factory, *, opened_head = SHA_A)` | — | Resolved work with an open pull request, linked to a release, and a queued independent review. |
| `_counts` | *(async)* `(db, release_id)` | — | — |
| `_verdict` | `(assignment_id, version, verdict = 'pass')` | — | — |
| `test_review_before_merge_keeps_an_approval_that_closes_once_after_the_merge` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_changed_delivery_or_an_unverified_merge_cannot_close_from_an_approval` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, change)` | `@databases`, `@pytest.mark.parametrize('change', ['resubmitted', 'wrong-target', 'stale-head'])` | — |
| `test_concurrent_closes_from_one_approval_close_once` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_merge_before_review_closes_on_the_verdict_and_a_rejection_is_never_held` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_a_rejection_while_the_pull_request_is_open_returns_the_work` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_people_cannot_close_before_the_merge_and_their_accept_waits_for_it` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch)` | `@databases` | — |
| `test_owner_acceptance_waits_for_the_merge` | *(async)* `(managed_store)` | — | — |
| `test_a_premature_closure_returns_to_implemented_with_its_history` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, monkeypatch)` | `@databases` | — |
| `test_the_pipeline_shows_the_merge_hold_and_the_contract_names_the_receipt` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `_held` | *(async)* `(db, task_factory, actor_factory, *, status = None, head = SHA_A, base = 'main', proof = False, commit = True)` | — | — |
| `test_a_hold_names_the_remedy_of_its_sentence` | *(async)* `(db_session, task_factory, actor_factory, seen, reason, remedy, message)` | `@pytest.mark.parametrize(('seen', 'reason', 'remedy', 'message'), [({'status': 'draft'}, 'draft', 'draft', f'{_PULL} is still a draft. {_STAYS}; mark the pull request ready, merge it, then run GitHub catch-up.'), ({'status': 'open'}, 'open', 'open', f'{_PULL} is open and not merged yet. {_STAYS} until WorkChord observes the merge; merge it, then run GitHub catch-up.'), ({'status': 'closed'}, 'closed_unmerged', 'closed_unmerged', f'{_PULL} was closed without merging. {_STAYS}; reopen and merge the pull request, or replace the task.'), ({}, 'unconfirmed', 'unconfirmed', 'WorkChord has not observed a provider-confirmed merge of pull request example/project#39. The work stays Implemented; run GitHub catch-up once the pull request has merged.'), ({'status': 'merged', 'proof': True, 'commit': False}, 'unconfirmed', 'commit_unknown', _UNNAMED.format(number=39)), ({'status': 'open', 'commit': False}, 'open', 'commit_unknown', _UNNAMED.format(number=39)), ({'status': 'merged', 'proof': True, 'base': 'release'}, 'wrong_target', 'wrong_target', f"{_PULL} merged into release, not the project's target branch main. {_STAYS}; submit the work again with a pull request into the project's target branch, and have it reviewed again."), ({'status': 'merged', 'proof': True, 'head': SHA_B}, 'stale_head', 'stale_head', f'The merged head of pull request example/project#39 is not the submitted commit {SHA_A}. {_STAYS}; submit the merged revision and have it reviewed again.')], ids=['draft', 'open', 'closed', 'unobserved', 'merged-without-commit', 'open-without-commit', 'wrong-target', 'stale-head'])` | — |
| `test_a_verified_merge_holds_nothing` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
| `test_an_unlinked_submission_names_the_commit_first_when_it_has_none` | *(async)* `(db_session, task_factory, actor_factory, commit, remedy, message)` | `@pytest.mark.parametrize(('commit', 'remedy', 'message'), [(True, 'not_linked', 'Pull request example/project#40 named by the submission is not linked to the task. The work stays Implemented; link the submitted pull request to the task and run GitHub catch-up.'), (False, 'commit_unknown', _UNNAMED.format(number=40))], ids=['with-commit', 'without-commit'])` | — |
| `test_too_many_links_name_their_own_remedy` | *(async)* `(db_session, task_factory, actor_factory)` | — | — |
