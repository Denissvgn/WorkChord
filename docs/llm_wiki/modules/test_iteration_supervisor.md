# test_iteration_supervisor Module

**Path:** `backend/tests/test_iteration_supervisor.py`

## Description

Process-loss coverage against a disposable WorkChord and provider.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish`, `iteration_supervisor` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentTaskAssignment`, `TaskEvent`, `TaskEvent`, `TaskEvent`, `TaskEvent`, `AgentActor`, `AgentActor`, `AgentRun`, `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent`, `TaskEvent`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent`, `TaskEvent` |
| `app.models.identity` | `Principal`, `ProjectMembership`, `WorkspaceAuthorityState` |
| `app.models.task` | `Task`, `Task`, `Task`, `Task`, `Task`, `Task`, `Task`, `Task`, `Task` |
| `app.services` | `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service`, `agent_work_service` |
| `app.services.agent_service` | `hash_api_key`, `hash_api_key`, `hash_api_key` |
| `asyncio` | `asyncio` |
| `collections` | `Counter` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `signal` | `signal` |
| `sqlalchemy` | `select`, `select`, `select`, `select`, `select`, `select`, `select`, `select`, `select`, `select` |
| `subprocess` | `subprocess` |
| `tests.support.host_names` | `REVIEWS` |
| `tests.support.preloaded_cli` | `InterpreterCli`, `PreloadedCli` |
| `tests.support.unusable_input` | `STATES`, `saved`, `shown`, `unusable` |
| `tests.test_agent_discovery_report` | `NOW`, `begin_as_worker`, `frozen_working_day`, `WORKER_SCOPES`, `WORKER_SCOPES` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_publish` | `FakeProvider`, `qualification_store`, `setup` |
| `time` | `time` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_supervisor.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_iteration_supervisor.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DisposableProvider](../entities/DisposableProvider.md) | 30 | `FakeProvider` | — |
| [FixtureDriver](../entities/FixtureDriver.md) | 106 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `runner` | *(async)* `(tmp_path, delivery_store, frozen_working_day, monkeypatch)` | `@pytest.fixture` | — |
| `_arguments` | `(args)` | — | — |
| `_status_arguments` | `(args)` | — | — |
| `_statuses` | *(async)* `(driver, args, *, now = NOW)` | — | — |
| `_run_arguments` | `(args)` | — | — |
| `version_five_runner` | *(async)* `(runner)` | `@pytest.fixture` | — |
| `_relocate` | `(args, tmp_path, *, retain_packet = False)` | — | — |
| `_authorize_merge` | `(driver, args, tmp_path)` | — | — |
| `test_replacement_process_reconciles_committed_operations` | *(async)* `(runner, tmp_path, monkeypatch, boundary)` | `@pytest.mark.parametrize('boundary', ['renew', 'push', 'create_pull_request', 'submit', 'merge'])` | — |
| `test_resume_near_recovered_renewal_deadline` | *(async)* `(runner, tmp_path, monkeypatch, delay_readback)` | `@pytest.mark.parametrize('delay_readback', [False, True], ids=['renew-before-push', 'hold-with-short-renewal'])` | — |
| `test_resume_stops_for_changed_workchord_authority` | *(async)* `(runner, tmp_path, change)` | `@pytest.mark.parametrize('change', ['drift', 'expired', 'lost'])` | — |
| `test_new_claim_generation_keeps_latest_version_without_rebinding` | *(async)* `(runner, tmp_path)` | — | — |
| `test_newer_work_decision_version_survives_fence_drift` | *(async)* `(runner, tmp_path)` | — | — |
| `test_newer_task_context_holds_before_first_push` | *(async)* `(version_five_runner, monkeypatch)` | — | — |
| `test_retry_budget_survives_two_interrupted_submit_attempts` | *(async)* `(runner, tmp_path, second_commits)` | `@pytest.mark.parametrize('second_commits', [False, True], ids=['absent', 'fulfilled'])` | — |
| `test_provider_recovery_routes_by_observation_and_budget` | *(async)* `(runner, tmp_path, boundary, effect_present)` | `@pytest.mark.parametrize(('boundary', 'effect_present'), [pytest.param('push', False, id='push-absent'), pytest.param('push', True, id='push-second-attempt-committed'), pytest.param('create_pull_request', False, id='pr-absent')])` | — |
| `test_temporary_worker_read_failure_preserves_worker_recovery` | *(async)* `(runner, tmp_path, boundary)` | `@pytest.mark.parametrize('boundary', ['renew', 'submit', 'saved_submit'])` | — |
| `test_advanced_renewal_does_not_override_publication_conflict` | *(async)* `(runner, tmp_path)` | — | — |
| `test_status_enforces_ninety_second_dispatch_window` | *(async)* `(runner, tmp_path, monkeypatch, pending_submit, server_ahead)` | `@pytest.mark.parametrize('server_ahead', [0, 95], ids=['in-sync', 'server-ahead'])`, `@pytest.mark.parametrize('pending_submit', [False, True], ids=['no-renewal-authority', 'outstanding-submit'])` | — |
| `test_brief_read_consumes_server_lease_window` | *(async)* `(runner, tmp_path, monkeypatch, server_ahead)` | `@pytest.mark.parametrize('server_ahead', [0, 95, -120], ids=['in-sync', 'server-ahead', 'host-ahead'])` | — |
| `test_durable_intent_save_consumes_dispatch_window` | *(async)* `(runner, monkeypatch, operation, delay, effects)` | `@pytest.mark.parametrize(('operation', 'delay', 'effects'), [('renew', 96, Counter()), ('push', 10, Counter()), ('push', 96, Counter()), ('create_pr', 10, Counter(push=1)), ('create_pr', 96, Counter(push=1)), ('submit', 10, Counter(push=1, create_pull_request=1)), ('submit', 96, Counter(push=1, create_pull_request=1))])` | — |
| `test_saved_response_takes_precedence_over_old_lease_expiry` | *(async)* `(runner, tmp_path, monkeypatch, boundary)` | `@pytest.mark.parametrize('boundary', ['renew', 'submit'])` | — |
| `test_expiry_uses_renewed_lease_deadline` | *(async)* `(runner, tmp_path, monkeypatch, saved_response)` | `@pytest.mark.parametrize('saved_response', [True, False], ids=['saved-response', 'observed-exhaustion'])` | — |
| `test_uncertain_publication_displays_both_paths_after_fence_expiry` | *(async)* `(runner, tmp_path, monkeypatch, boundary, effect_present)` | `@pytest.mark.parametrize('boundary', ['push', 'create_pull_request'])`, `@pytest.mark.parametrize('effect_present', [True, False], ids=['present', 'absent'])` | — |
| `test_new_base_conflict_takes_precedence_over_recorded_expiry` | *(async)* `(runner, tmp_path, monkeypatch)` | — | — |
| `test_exhausted_push_can_retry_provider_readback_without_dispatch` | *(async)* `(runner, tmp_path)` | — | — |
| `test_unobserved_submit_can_be_confirmed_after_dispatch_window` | *(async)* `(runner, tmp_path, monkeypatch, remaining)` | `@pytest.mark.parametrize('remaining', [90, -1], ids=['dispatch-deadline', 'expired'])` | — |
| `test_newer_drift_supersedes_saved_renewal_response` | *(async)* `(runner, tmp_path, monkeypatch)` | — | — |
| `test_two_pre_effect_renewal_cuts_route_actual_expiry_to_pm` | *(async)* `(runner, tmp_path, monkeypatch)` | — | — |
| `_other_worker_key` | *(async)* `(factory)` | — | — |
| `test_reconnected_worker_supersedes_recorded_identity_loss` | *(async)* `(runner, tmp_path, monkeypatch, boundary, failure)` | `@pytest.mark.parametrize(('boundary', 'failure'), [('push', None), ('create_pull_request', None), ('submit', None), ('submit', '503'), ('submit', 'timeout')])` | — |
| `test_exhausted_submit_reconciles_when_original_running_run_is_visible_again` | *(async)* `(runner, tmp_path)` | — | — |
| `test_status_preserves_recorded_worker_identity_loss` | *(async)* `(runner, tmp_path, monkeypatch, boundary, missing)` | `@pytest.mark.parametrize(('boundary', 'missing'), [('push', 'actor'), ('create_pull_request', 'actor'), ('submit', 'actor'), ('submit', 'run'), ('saved_submit', 'assignment')])` | — |
| `test_non_draft_submit_hold_survives_offline_status` | *(async)* `(runner, tmp_path)` | — | — |
| `test_attachment_hold_blocks_pr_until_checkout_attached` | *(async)* `(runner, tmp_path)` | — | — |
| `test_publication_authorization_precedes_expired_fence` | *(async)* `(runner, monkeypatch)` | — | — |
| `test_missing_merge_effect_requires_coordinator_without_second_dispatch` | *(async)* `(runner, tmp_path)` | — | — |
| `test_authorized_merge_live_status_checks_readiness_before_dispatch` | *(async)* `(runner, tmp_path)` | — | — |
| `test_unusable_submission_packet_is_saved_by_its_purpose` | *(async)* `(runner, tmp_path, state, beside)` | `@pytest.mark.parametrize('state,beside', [*((state, False) for state in STATES), ('missing', True), ('not JSON', True), ('not an object', True)])` | — |
| `test_unusable_merge_authorization_is_saved_by_its_purpose` | *(async)* `(runner, tmp_path, state)` | `@pytest.mark.parametrize('state', STATES)` | — |
| `test_reviewer_journal_beside_the_journal_is_named_by_resume_and_by_a_live_status` | *(async)* `(runner, tmp_path)` | — | — |
| `test_unusable_qualification_is_saved_by_its_purpose` | *(async)* `(runner, tmp_path)` | — | — |
| `test_submit_confirmation_status_names_next_owner` | *(async)* `(runner, tmp_path, saved_response)` | `@pytest.mark.parametrize('saved_response', [False, True], ids=['exhausted', 'saved-response'])` | — |
| `test_exhausted_renewal_status_names_coordinator` | *(async)* `(runner, tmp_path, monkeypatch, resume_before_status)` | `@pytest.mark.parametrize('resume_before_status', [True, False], ids=['persisted-hold', 'before-resume'])` | — |
| `test_failed_receipt_is_retained_after_same_key_retry` | *(async)* `(runner, tmp_path)` | — | — |
| `test_final_dispatch_timeout_persists_exhausted_owner` | *(async)* `(runner, tmp_path, action)` | `@pytest.mark.parametrize('action', ['renew', 'submit', 'confirm_submit'])` | — |
| `test_fulfillment_readback_does_not_claim_current_canonical_state` | *(async)* `(runner, tmp_path)` | — | — |
| `test_second_claim_read_preserves_newer_version_during_submit_confirmation` | *(async)* `(version_five_runner, monkeypatch)` | — | — |
| `test_saved_submission_receipt_recovers_after_worker_state_advances` | *(async)* `(runner, tmp_path, change)` | `@pytest.mark.parametrize('change', ['new_claim', 'new_claim_after_lost_response', 'older_run'])` | — |
| `test_legacy_status_restores_last_verified_receipt` | *(async)* `(runner)` | — | — |
| `test_competing_fulfillment_cannot_confirm_journaled_submit` | *(async)* `(runner, tmp_path, same_key)` | `@pytest.mark.parametrize('same_key', [False, True])` | — |
| `test_failed_attachment_is_remembered_for_its_own_checkout_only` | `(tmp_path)` | — | — |
| `test_merge_holds_without_exact_target_at_dispatch` | *(async)* `(runner, tmp_path, github_adapter)` | `@pytest.mark.parametrize('github_adapter', [False, True])` | — |
| `test_required_hosted_check_results` | `(checks, expected)` | `@pytest.mark.parametrize(('checks', 'expected'), [([{'name': 'build', 'bucket': 'skipping'}], False), ([{'name': 'docs', 'bucket': 'skipping'}], False), ([{'name': 'build', 'bucket': 'pass'}, {'name': 'docs', 'bucket': 'skipping'}], True), ([{'name': 'build', 'bucket': 'pass'}, {'name': 'docs', 'bucket': 'pending'}], False), ([{'name': 'build', 'bucket': 'pass'}, {'name': 'build', 'bucket': 'skipping'}], False)])` | — |
| `test_git_push_timeout_reconciles_remote_before_retry` | *(async)* `(runner, tmp_path, remote)` | `@pytest.mark.parametrize('remote', ['committed', 'absent'])` | — |
| `test_git_reattaches_relocated_checkout_without_a_second_push` | `(tmp_path, monkeypatch)` | — | — |
