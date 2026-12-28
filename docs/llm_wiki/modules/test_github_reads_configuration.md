# test_github_reads_configuration Module

**Path:** `backend/tests/test_github_reads_configuration.py`

## Description

A server reads GitHub only when it is set up to; a demo never does, whatever it is given.

``wire`` stands at httpx's own network transport, below every client the application creates, so it counts
any request that would leave the process, whichever code sent it.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.config` | `Settings`, `get_settings` |
| `app.mcp_agent_tools` | `get_github_reconciliation` |
| `app.models.agent` | `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `CommandAudit` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.schemas.agent` | `AgentPipelinePageQuery` |
| `app.schemas.system_settings` | `GitHubRuntimeSettingsUpdate` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_service` | `GitHubStatusService`, `github_reads_refusal` |
| `app.services.manual_provenance_service` | `ManualProvenanceService` |
| `app.services.pipeline_read_service` | `PipelineReadService` |
| `app.services.system_settings_service` | `RuntimeSettingsError`, `RuntimeSettingsService` |
| `app.services.task_service` | `TaskService` |
| `cryptography.fernet` | `Fernet` |
| `http.server` | `BaseHTTPRequestHandler`, `ThreadingHTTPServer` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `event`, `func`, `select`, `update` |
| `tests.test_delivery_merge_gate` | `_observe`, `_reviewed_delivery` |
| `tests.test_delivery_prerequisite_tools` | `PM_KEY`, `linked_team`, `transport_api` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `SHA_A`, `SHA_B`, `FakeGitHub`, `_delivery`, `_project` |
| `tests.test_held_acceptance` | `_accept`, `_merge`, `_reviewer` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_manual_provenance_record` | `provenance_scope`, `task_state`, `write` |
| `tests.test_review_provenance_transports` | `databases` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |
| `threading` | `threading` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_github_reads_configuration.py"]
    n1 --> n0
    click n1 "../modules/test_github_reads_configuration.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (28) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 1 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Wire](../entities/Wire.md) | 74 | `FakeGitHub` | — |
| [_Provider](../entities/Provider.md) | 613 | `BaseHTTPRequestHandler` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `server` | `(monkeypatch)` | `@pytest.fixture` | Set the GitHub part of the server's environment; anything not named is absent. |
| `wire` | `(monkeypatch)` | `@pytest.fixture` | — |
| `_saved` | *(async)* `(factory, task_id, link_id)` | — | Everything a read could change about the task's pull request evidence. |
| `_read` | *(async)* `(call, entry, task_id, link_id)` | — | — |
| `test_a_refused_read_sends_nothing_and_leaves_the_saved_evidence` | *(async)* `(linked_team, wire, server, monkeypatch, transport, entry, environment, kind)` | `@REFUSED`, `@pytest.mark.parametrize(('transport', 'entry'), READS)` | — |
| `test_recording_provenance_is_refused_with_the_cause_and_records_nothing` | *(async)* `(delivery_store, wire, server, environment, kind)` | `@REFUSED` | — |
| `test_a_configured_server_reads_the_pull_request_and_its_checks` | *(async)* `(linked_team, wire, server, monkeypatch, transport, entry, environment, authorization)` | `@pytest.mark.parametrize(('environment', 'authorization'), [({'GITHUB_TOKEN': TOKEN}, f'Bearer {TOKEN}'), ({'GITHUB_ANONYMOUS_READS': 'true'}, None), ({'GITHUB_TOKEN': TOKEN, 'GITHUB_ANONYMOUS_READS': 'true'}, f'Bearer {TOKEN}')], ids=['token', 'without-token', 'token-wins'])`, `@pytest.mark.parametrize(('transport', 'entry'), READS)` | — |
| `test_a_provider_failure_stays_a_provider_failure` | *(async)* `(linked_team, wire, server, monkeypatch, caplog, entry, answer, message, code)` | `@pytest.mark.parametrize(('answer', 'message', 'code'), [(httpx.Response(401, json={'message': 'Bad credentials'}), 'GitHub returned 401', 'unauthorized'), (httpx.Response(403, json={'message': 'Forbidden'}), 'GitHub returned 403', 'forbidden'), (httpx.Response(500, json={}), 'GitHub returned 500', 'server_error'), (httpx.ConnectTimeout('slow'), 'GitHub request timed out', 'timeout'), (httpx.ConnectError('text of the network library'), 'GitHub request failed', 'unreachable')], ids=['wrong-token', 'forbidden', 'outage', 'timeout', 'unreachable'])`, `@pytest.mark.parametrize('entry', ['refresh', 'catch-up'])` | — |
| `test_the_setting_is_saved_audited_and_resolved_like_its_neighbours` | *(async)* `(managed_store, server)` | — | — |
| `test_the_environment_value_is_off_by_default_and_never_guessed` | `(server)` | — | — |
| `test_a_saved_value_that_is_no_boolean_never_allows_a_read` | *(async)* `(linked_team, wire, server)` | — | — |
| `test_changing_the_setting_in_a_demo_turns_nothing_on` | *(async)* `(linked_team, wire, server, monkeypatch)` | — | — |
| `test_a_hold_keeps_its_facts_and_recommends_no_refused_read` | *(async)* `(db_session, task_factory, actor_factory, wire, server, environment, kind, status, proof, submitted, reason, observes)` | `@REFUSED`, `@pytest.mark.parametrize(('status', 'proof', 'submitted', 'reason', 'observes'), [(None, False, SHA_A, 'unconfirmed', True), ('open', False, SHA_A, 'open', True), ('draft', False, SHA_A, 'draft', True), ('closed', False, SHA_A, 'closed_unmerged', True), ('merged', True, SHA_B, 'stale_head', False)], ids=['unobserved', 'open', 'draft', 'closed', 'stale-head'])` | — |
| `test_every_view_of_a_held_task_agrees_and_a_webhook_still_closes_it` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, server, environment, kind)` | `@databases`, `@REFUSED` | — |
| `test_the_reconciliation_names_the_cause_where_it_would_recommend_a_read` | *(async)* `(db_session, task_factory, actor_factory, wire, server, environment, kind)` | `@REFUSED` | — |
| `state` | *(async)* `(request, db_session, server)` | `@pytest.fixture(params=[(demo, token, choice) for demo in (False, True) for token in TOKENS for choice in CHOICES], ids=lambda state: '-'.join(('demo' if state[0] else 'server', f'token-{state[1]}', f'setting-{state[2]}')))` | One server state: the session it was saved in, what a read there does, and the token it sends. |
| `test_a_read_is_sent_only_as_the_state_says` | *(async)* `(state, task_factory, actor_factory, wire)` | — | — |
| `test_the_hold_says_what_a_read_would_do` | *(async)* `(state, task_factory, actor_factory)` | — | — |
| `test_the_next_action_says_what_a_read_would_do` | *(async)* `(state, task_factory, actor_factory)` | — | — |
| `test_the_settings_answer_says_what_a_read_would_do` | *(async)* `(state)` | — | — |
| `test_the_settings_answer_has_a_token_only_when_one_would_be_sent` | *(async)* `(state)` | — | — |
| `test_a_new_address_asks_for_a_new_token_only_when_there_is_one` | *(async)* `(state)` | — | — |
| `test_a_token_that_cannot_be_decrypted_is_never_said_to_be_used` | *(async)* `(db_session, task_factory, actor_factory, wire, server)` | — | — |
| `test_a_list_of_held_tasks_reads_the_setting_once` | *(async)* `(db_session, task_factory, actor_factory, server)` | — | — |
| `test_a_command_that_changes_the_setting_answers_with_the_change` | *(async)* `(db_session, server)` | — | — |
| `test_a_hold_names_why_no_read_is_advised` | *(async)* `(db_session, task_factory, actor_factory, server, environment, status, reads, message)` | `@pytest.mark.parametrize(('environment', 'status', 'reads', 'message'), [(UNCONFIGURED, 'open', 'off', f'{_HELD} is open and not merged yet. The work stays Implemented until WorkChord observes the merge; merge the pull request. This server is not configured to read GitHub. A GitHub webhook can still update the pull request. Otherwise a workspace owner or operator has to save a GitHub token in Settings → GitHub, or allow reading public repositories without a token there.'), (DEMO, 'closed', 'demo', f'{_HELD} was closed without merging. The work stays Implemented; reopen and merge the pull request, or replace the task. {_DEMO_CAUSE}')], ids=['off-open', 'demo-closed'])` | — |
| `test_a_sentence_that_advises_no_read_names_no_cause` | *(async)* `(db_session, task_factory, actor_factory, server)` | — | — |
| `test_only_a_merge_hold_step_carries_a_remedy_or_a_cause` | *(async)* `(linked_team, wire, server, monkeypatch)` | — | — |
| `test_an_unreadable_token_names_that_cause` | *(async)* `(db_session, task_factory, actor_factory, wire, server)` | — | — |
| `test_a_token_that_cannot_be_sent_is_not_quoted_to_anyone` | *(async)* `(db_session, task_factory, actor_factory, wire, server)` | — | — |
| `test_no_part_of_a_token_that_cannot_be_sent_reaches_an_answer_or_the_log` | *(async)* `(db_session, task_factory, actor_factory, server, caplog)` | `@pytest.mark.allow_network` | A real transport, so that the libraries below would write the header they refuse into their own records. |
