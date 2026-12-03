# test_delivery_prerequisite_tools Module

**Path:** `backend/tests/test_delivery_prerequisite_tools.py`

## Description

Agents read GitHub reconciliation, run catch-up and retarget delivery prerequisites with the REST authority.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.agent_contract` | `agent_contract_features` |
| `app.authority` | `Authority`, `AuthorityError`, `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.external_link` | `ExternalLink`, `ExternalLink`, `ExternalLink` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.models.user_session` | `UserSession` |
| `app.schemas.delivery_dependency` | `DeliveryDependencyRetarget` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.identity_service` | `digest` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.utils.time` | `utc_now` |
| `contextlib` | `asynccontextmanager` |
| `datetime` | `timedelta` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.support.merge` | `record_verified_merge` |
| `tests.test_acceptance_attribution` | `historical_acceptance`, `historical_acceptance` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `FakeGitHub`, `MERGE`, `REPO`, `SHA_A`, `SHA_B`, `_delivery_payload`, `github` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_prerequisite_tools.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_delivery_prerequisite_tools.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (25) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_agent` | *(async)* `(db, key, name, *, scopes, memberships)` | — | — |
| `linked_team` | *(async)* `(managed_store)` | `@pytest.fixture` | The PM manages both projects; the others are refused for team scope, project role or credential scope. |
| `team` | *(async)* `(linked_team)` | `@pytest.fixture` | — |
| `_submitted_run` | `(task_id, actor_id, number, sha)` | — | — |
| `_review_submissions` | *(async)* `(managed_store, prerequisite, heads)` | — | — |
| `_observe_merge` | *(async)* `(factory, link_id, base)` | — | — |
| `_version` | *(async)* `(factory, task_id)` | — | — |
| `transport_api` | *(async)* `(transport, factory, monkeypatch)` | `@asynccontextmanager` | Call one command through REST or MCP; a refusal returns the error text instead of the result. |
| `_nothing` | *(async)* `()` | `@asynccontextmanager` | — |
| `test_opened_pull_links_share_rest_mcp_permissions_and_reconciliation` | *(async)* `(managed_store, monkeypatch, github)` | — | — |
| `signed_pull_delivery` | `(monkeypatch)` | `@pytest.fixture` | — |
| `test_pull_link_edits_preserve_current_observation` | *(async)* `(managed_store, github, signed_pull_delivery)` | — | — |
| `test_retargeted_task_link_can_register_both_pull_requests` | *(async)* `(managed_store, monkeypatch, github, signed_pull_delivery, writer, key_edit, expected_key)` | `@pytest.mark.parametrize(('writer', 'key_edit', 'expected_key'), [pytest.param('rest', {}, 'example/project#52', id='url-only'), pytest.param('mcp', {'external_key': 'example/project#51'}, 'Example/Project#52', id='echoed-key'), pytest.param('rest', {'external_key': 'example/project#52'}, 'example/project#52', id='new-key'), pytest.param('rest', {'external_key': 'example/project#53'}, 'example/project#53', id='caller-key'), pytest.param('rest', {'external_key': None}, None, id='clear-key'), pytest.param('rest', {'external_key': ''}, '', id='empty-key'), pytest.param('generic', {}, 'example/project#53', id='inherited-caller-key'), pytest.param('keyless', {}, None, id='inherited-null-key')])` | — |
| `test_task_link_edits_can_leave_pull_membership` | *(async)* `(managed_store, github, signed_pull_delivery, destination, url, expected_key, identity)` | `@pytest.mark.parametrize(('destination', 'url', 'expected_key', 'identity'), [pytest.param('clear', None, None, {}, id='null-url'), pytest.param('clear', ' ', None, {}, id='blank-url'), pytest.param('custom', None, None, {}, id='provider-only'), pytest.param('generic', 'https://example.com/handbook', 'handbook', {}, id='generic-url'), pytest.param('github', f'{REPO}/issues/51', 'example/project#51', {'github_type': 'issue', 'number': 51}, id='issue'), pytest.param('github', f'{REPO}/tree/Release', 'example/project@Release', {'github_type': 'branch', 'branch': 'Release'}, id='branch'), pytest.param('github', f'{REPO}/releases/tag/v2', 'example/project@refs/tags/v2', {'github_type': 'tag', 'tag': 'v2'}, id='tag'), pytest.param('github', f'{REPO}/pull/51/commits/{SHA_A}', f'example/project@{SHA_A}', {'github_type': 'commit', 'sha': SHA_A}, id='commit-under-pull')])` | — |
| `test_task_link_edits_can_enter_pull_membership` | *(async)* `(managed_store, origin, expected_key)` | `@pytest.mark.parametrize(('origin', 'expected_key'), [pytest.param('issue', 'example/project#52', id='typed-issue'), pytest.param('branch', 'example/project#52', id='typed-branch'), pytest.param('custom', 'release-note', id='provider-only')])` | — |
| `_retarget` | `(call, key, task_id, edge_id, version, branch, receipt)` | — | — |
| `_add` | `(call, key, task_id, target_id, version, branch, receipt)` | — | — |
| `_list` | `(call, key, task_id)` | — | — |
| `test_new_tools_declare_their_inputs_and_contract_features` | *(async)* `()` | — | — |
| `test_retarget_body_requires_an_explicit_branch_or_null` | `()` | — | — |
| `test_retarget_releases_and_holds_dependent_work_and_is_on_the_timeline` | *(async)* `(team, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_an_mcp_retry_with_the_same_key_replays_the_receipt` | *(async)* `(team, monkeypatch)` | — | — |
| `test_another_teams_pm_and_read_only_credentials_change_nothing` | *(async)* `(team, github, transport, key, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('key', [OTHER_PM_KEY, VIEWER_KEY, READER_KEY])` | — |
| `test_an_observer_session_reads_but_cannot_retarget_or_catch_up` | *(async)* `(team, github)` | — | — |
| `test_catch_up_records_the_missed_merge_and_releases_the_dependent` | *(async)* `(linked_team, managed_store, github, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_catch_up_records_every_linked_pull_requests_own_observation` | *(async)* `(team, github, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_catch_up_over_several_links_keeps_acceptance_only_for_the_submitted_heads` | *(async)* `(linked_team, managed_store, github, transport, case, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('case', ['heads_match', 'one_head_moved', 'late_submission', 'provider_error_and_match'])` | — |
| `accepted_unlinked` | *(async)* `(managed_store)` | `@pytest.fixture` | A closed prerequisite accepted on a submitted pull request that was never linked to it. |
| `_accepted` | *(async)* `(factory, task_id)` | — | — |
| `test_linking_the_merged_pull_request_after_closure_keeps_the_dependent_released` | *(async)* `(accepted_unlinked, github, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_the_stale_acceptance_hold_names_a_reopen_command_that_succeeds_verbatim` | *(async)* `(accepted_unlinked, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
