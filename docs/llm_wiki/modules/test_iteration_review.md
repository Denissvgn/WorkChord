# test_iteration_review Module

**Path:** `backend/tests/test_iteration_review.py`

## Description

Exercise reviewer reconciliation through the CLI and a disposable WorkChord app.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_review`, `iteration_supervisor`, `iteration_supervisor` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentModelCatalogEntry` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.project` | `Project` |
| `app.models.team_member` | `TeamMember` |
| `app.schemas.task` | `TaskCreate` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.task_service` | `TaskService` |
| `asyncio` | `asyncio` |
| `contextlib` | `ExitStack` |
| `datetime` | `timedelta` |
| `functools` | `partial` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `importlib.metadata` | `entry_points` |
| `json` | `json` |
| `multiprocessing` | `multiprocessing` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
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
    n1 --> n0
    click n1 "../modules/test_iteration_review.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `command_headers` | `(key, operation)` | — | — |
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
| `test_resumed_merge_checks_the_reviewer_again_after_waiting_for_hosted_checks` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_rejection_records_no_pre_merge_approval` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_server_approval_before_merge_closes_once_after_merge` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
| `test_server_approval_goes_stale_after_a_material_change` | *(async)* `(delivery)` | — | — |
| `test_server_path_after_merge_closes_with_the_verdict` | *(async)* `(delivery)` | — | — |
| `test_merge_guard_requires_workchord_record_of_the_server_approval` | *(async)* `(delivery, tmp_path, monkeypatch)` | — | — |
