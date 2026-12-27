# test_iteration_review Module

**Path:** `backend/tests/test_iteration_review.py`

## Description

Exercise reviewer reconciliation through the CLI and a disposable WorkChord app.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_review`, `iteration_supervisor`, `iteration_supervisor`, `iteration_supervisor`, `iteration_supervisor`, `iteration_supervisor`, `iteration_delivery`, `iteration_release`, `iteration_supervisor`, `iteration_supervisor`, `iteration_supervisor`, `iteration_supervisor`, `iteration_release`, `iteration_supervisor` |
| `app.cli.iteration_ci` | `naming_files_beside` |
| `app.cli.iteration_coordinator` | `Scope` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentModelCatalogEntry` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.project` | `Project` |
| `app.models.team_member` | `TeamMember` |
| `app.schemas.task` | `TaskCreate` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.system_settings_service` | `RuntimeSettingsService` |
| `app.services.task_service` | `TaskService` |
| `argparse` | `Namespace` |
| `asyncio` | `asyncio` |
| `contextlib` | `ExitStack`, `ExitStack` |
| `datetime` | `timedelta` |
| `functools` | `partial` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `importlib.metadata` | `entry_points` |
| `json` | `json` |
| `multiprocessing` | `multiprocessing` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `subprocess` | `subprocess` |
| `tests.support.host_names` | `CHECKOUT`, `REVIEWS`, `names_host` |
| `tests.support.unusable_input` | `STATES`, `saved`, `unusable` |
| `tests.test_agent_discovery_report` | `frozen_working_day` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_review.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_iteration_review.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (23) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `command_headers` | `(key, operation)` | — | — |
| `timed_out` | `(root)` | — | — |
| `signed_merge` | `(observed)` | — | — |
| `restarted_reviewer` | `(channel, args, provider)` | — | Run the real command in a fresh interpreter with only fixture transports. |
| `submitted_delivery` | *(async)* `(tmp_path, delivery_store, frozen_working_day, monkeypatch, request, deployed_agent_skill_release)` | `@pytest.fixture` | — |
| `delivery` | *(async)* `(submitted_delivery)` | `@pytest.fixture` | — |
| `test_review_and_merge_replay` | *(async)* `(delivery, merge_first)` | `@pytest.mark.parametrize('submitted_delivery', ['supervised', 'publisher-policy'], indirect=True)`, `@pytest.mark.parametrize('merge_first', [False, True])` | — |
| `test_merge_before_coordinator_readback_and_duplicate_replay` | *(async)* `(submitted_delivery, ingress)` | `@pytest.mark.parametrize('ingress', ['catch-up', 'webhook'])` | — |
| `test_resubmission_batch_replay` | *(async)* `(submitted_delivery, merge_first)` | `@pytest.mark.parametrize('submitted_delivery', ['resubmission'], indirect=True)`, `@pytest.mark.parametrize('merge_first', [False, True], ids=['assess-first', 'catch-up-first'])` | — |
| `test_resubmission_batch_holds_intervening_change` | *(async)* `(delivery, change)` | `@pytest.mark.parametrize('submitted_delivery', ['resubmission'], indirect=True)`, `@pytest.mark.parametrize('change', ['new-link', 'historical-refresh', 'historical-evidence', 'task-edit'])` | — |
| `test_batch_cannot_substitute_an_earlier_merge` | *(async)* `(delivery)` | `@pytest.mark.parametrize('submitted_delivery', ['resubmission'], indirect=True)` | — |
| `test_retained_batch_rechecks_link_identity_and_submission_evidence` | *(async)* `(submitted_delivery, capsys)` | `@pytest.mark.parametrize('submitted_delivery', ['resubmission'], indirect=True)` | — |
| `test_review_requires_retained_attribution_for_every_coordinator_revision` | *(async)* `(submitted_delivery, capsys)` | — | — |
| `test_coordinator_holds_drift_before_first_readback` | *(async)* `(submitted_delivery, drift)` | `@pytest.mark.parametrize('drift', ['material', 'reverted', 'head', 'target'])` | — |
| `test_first_assessment_reads_a_verification_assignment_issued_after_merge` | *(async)* `(delivery)` | — | — |
| `test_new_provider_event_racing_verdict_requires_another_current_fence` | *(async)* `(delivery)` | — | — |
| `test_provider_merge_without_workchord_ingestion_remains_pending` | *(async)* `(delivery)` | — | — |
| `test_visible_queued_owner_with_changed_queue_fence_is_preserved` | *(async)* `(delivery)` | — | — |
| `test_closed_unmerged_and_changed_head_require_reconciliation` | *(async)* `(delivery)` | — | — |
| `test_provider_states_recorded_by_workchord_keep_review_pending` | *(async)* `(delivery)` | — | — |
| `test_unavailable_server_approval_holds_without_posting` | *(async)* `(delivery)` | — | — |
| `test_material_change_before_renewal_requires_fresh_assessment` | *(async)* `(delivery)` | — | — |
| `test_rejection_routes_back_to_submitting_worker` | *(async)* `(delivery)` | — | — |
| `test_misbound_approval_cannot_close` | *(async)* `(delivery, fault)` | `@pytest.mark.parametrize('fault', ['target', 'fork', 'pr', 'missing_merge_commit', 'reviewer', 'criterion', 'task_version'])` | — |
| `test_review_path_follows_live_capabilities` | *(async)* `(delivery, monkeypatch, server_version, capsys)` | `@pytest.mark.parametrize('server_version', ['1.11.0', '1.12.0'], ids=['release-compatibility', 'advertised'])` | — |
| `_guard` | *(async)* `(f, monkeypatch, fields, submission, authorization)` | — | Run the merge guard as the coordinator, with its own admin-scoped WorkChord read. |
| `test_pre_merge_approval_binds_the_merge_guard` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_forged_review_journal_cannot_authorize_a_merge` | *(async)* `(delivery, tmp_path, monkeypatch, forgery)` | `@pytest.mark.parametrize('forgery', ['unknown-reviewer', 'unknown-assignment', 'released-assignment'])` | — |
| `test_resumed_merge_checks_the_reviewer_again_after_waiting_for_hosted_checks` | *(async)* `(delivery, tmp_path, monkeypatch, beside)` | `@pytest.mark.parametrize('beside', [True, False])` | — |
| `test_rejection_records_no_pre_merge_approval` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_server_approval_before_merge_closes_once_after_merge` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_server_approval_goes_stale_after_a_material_change` | *(async)* `(delivery)` | — | — |
| `test_server_path_after_merge_closes_with_the_verdict` | *(async)* `(delivery)` | — | — |
| `test_merge_guard_requires_workchord_record_of_the_server_approval` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `supervised` | `(f, *, merge_head = MERGE)` | — | Give the fixture's publication journal the supervisor state a delivered candidate has. |
| `accept` | *(async)* `(f)` | — | Assess, merge and accept the submitted candidate, which closes its task. |
| `test_accepted_delivery_stays_discoverable_for_its_deployment` | *(async)* `(delivery, capsys)` | — | — |
| `test_lost_merge_and_acceptance_are_both_recovered_after_the_task_closed` | *(async)* `(delivery, capsys)` | — | — |
| `test_coordinator_pass_recovers_a_lost_merge_and_then_the_acceptance` | *(async)* `(delivery, monkeypatch)` | — | — |
| `coordinator_pass` | `(f, monkeypatch, provider, confirm = pytest.fail, *, authorized = ALL_STAGES, requested = ALL_STAGES, host = ALL_STAGES)` | — | The step of a `deliver` pass for this delivery, in its own process and with its own credential. |
| `test_held_approval_is_read_after_the_pull_request_was_merged_by_hand` | *(async)* `(delivery, monkeypatch)` | — | — |
| `authorized_merge` | *(async)* `(f, **authorization)` | — | Record a merge authorization, and return a provider that can merge exactly this candidate. |
| `test_interrupted_merge_is_read_back_and_kept_as_interrupted` | *(async)* `(delivery, monkeypatch)` | — | — |
| `live_action` | `(f, provider)` | — | What `status --live` names as the next action, read without a write. |
| `test_merge_that_changed_at_the_provider_before_the_acceptance_is_reconciled` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_state_that_a_step_changed_is_saved_when_the_pass_ends` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_pass_reads_a_submission_that_no_coordinator_confirmed_yet` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_accepted_candidate_takes_no_merge_authorization_and_only_its_own_merge` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_replaced_coordinator_does_not_merge` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_merge_stage_that_one_profile_leaves_out_names_who_can_add_it` | *(async)* `(delivery, monkeypatch, profile, owner)` | `@pytest.mark.parametrize('profile,owner', [('authorized', 'instance profile owner'), ('requested', 'instance profile owner'), ('host', 'host owner')])` | — |
| `test_unusable_reviewer_journal_holds_without_a_host_path_in_the_journal` | *(async)* `(delivery, monkeypatch, directory, state)` | `@pytest.mark.parametrize('state,directory', [*((state, directory) for state in ('missing', 'not JSON', 'not an object') for directory in ('.', REVIEWS, f'../{REVIEWS}')), *((state, f'../{REVIEWS}') for state in STATES if state not in ('missing', 'not JSON', 'not an object'))])` | — |
| `test_text_from_outside_is_replaced_in_the_task_journal` | *(async)* `(delivery, monkeypatch, capsys, fails, blocker, action)` | `@pytest.mark.parametrize('fails,blocker,action', [(lambda root: iteration_publish._git(root / CHECKOUT, 'status'), 'Git inspection failed (FileNotFoundError ENOENT); check the checkout on the host that ran the command', 'reconcile'), (lambda root: iteration_publish._git(root, 'rev-parse', '--resolve-git-dir', str(root)), 'Git inspection failed (git rev-parse: exit code 128); check the checkout on the host that ran the command', 'reconcile'), (lambda root: (root / 'reviews/first.json').read_bytes(), 'Read unavailable (FileNotFoundError ENOENT); retry reconciliation', 'retry_readback'), (lambda root: (root / 'first.json').read_bytes(), 'Read unavailable (FileNotFoundError ENOENT for first.json); retry reconciliation', 'retry_readback'), (lambda root: (root.parent / CHECKOUT).read_bytes(), 'Read unavailable (FileNotFoundError ENOENT); retry reconciliation', 'retry_readback'), (timed_out, 'Read unavailable (gh pr: no result after 60 seconds); retry reconciliation', 'retry_readback'), (lambda root: httpx.Response(502, request=httpx.Request('GET', 'http://test/api/tasks/7?x=1'), text=str(root)).raise_for_status(), 'Read unavailable (HTTP 502 at /api/tasks/7); retry reconciliation', 'retry_readback')])` | — |
| `test_way_out_of_a_pull_request_that_was_not_observed_works_on_the_server` | *(async)* `(delivery, monkeypatch)` | — | Follow the text of the hold with the server's own routes, and read the task as the release does. |
| `test_shipped_release_can_be_opened_again_on_the_server_for_another_cut` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_acceptance_counts_only_for_the_submitted_candidate_and_its_merge` | *(async)* `(delivery, monkeypatch)` | — | Change one fact of the accepted task at a time; each of them alone keeps the acceptance out of the journal. |
| `test_acceptance_is_recorded_only_in_a_supervised_journal_that_may_be_written` | *(async)* `(delivery, monkeypatch)` | — | — |
| `test_acceptance_of_another_merge_is_refused` | *(async)* `(delivery, capsys)` | — | — |
