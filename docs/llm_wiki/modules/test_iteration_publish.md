# test_iteration_publish Module

**Path:** `backend/tests/test_iteration_publish.py`

## Description

Crash recovery and exact-candidate guards for local publication.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `project_ci_jobs`, `collect_qualification`, `_workflow_checks`, `digest`, `project_ci_contract`, `digest`, `digest` |
| `app.cli.iteration_ci_jobs` | `PYTHON`, `SHARDED_AGGREGATE`, `digest`, `execution_plan`, `aggregate_components`, `WorkflowJob`, `execution_plan`, `execution_plan`, `execution_plan`, `CHECKOUT`, `PYTHON`, `UPLOAD` |
| `app.cli.iteration_publish` | `Hold`, `WorkChordClient`, `publish`, `validate_ci_receipt`, `project_ci_contract`, `validate_provider_candidate`, `validate_provider_candidate`, `GitHubCli`, `GitHubCli`, `GitHubCli`, `project_ci_contract`, `WorkChordClient`, `WorkChordClient`, `WorkChordClient`, `CoordinatorReadbackClient`, `coordinator_readback`, `CoordinatorReadbackClient`, `coordinator_readback`, `coordinator_readback`, `coordinator_readback`, `GitHubCli`, `GitHubCli`, `GitHubCli`, `main` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState`, `ProjectMembership` |
| `app.schemas.agent` | `AgentWorkSubmit` |
| `asyncio` | `asyncio` |
| `copy` | `copy` |
| `datetime` | `datetime`, `timezone` |
| `functools` | `partial` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `platform` | `platform` |
| `pytest` | `pytest` |
| `qualify_iteration_job` | `issue_job`, `issue_job` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `sqlalchemy` | `select` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `tests.support.host_names` | `toml` |
| `tests.test_agent_discovery_report` | `WORKER_SCOPES`, `begin_as_worker`, `frozen_working_day` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `types` | `SimpleNamespace` |
| `yaml` | `yaml`, `yaml`, `yaml`, `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_publish.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_iteration_publish.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FakeProvider](../entities/test_iteration_publish_FakeProvider.md) | 32 | — | — |
| [FakeWorkChord](../entities/FakeWorkChord.md) | 63 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `qualification_store` | `(tmp_path, monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `test_qualification_rejects_equal_trees_with_different_ancestry` | `(tmp_path)` | — | — |
| `setup` | `(tmp_path: Path, *, instance: str = 'https://workchord.example/api', project_id = 7)` | — | — |
| `test_resume_after_provider_created_pr_does_not_duplicate` | `(tmp_path)` | — | — |
| `test_resume_after_workchord_submit_replays_same_key` | `(tmp_path)` | — | — |
| `test_changed_head_or_project_ci_receipt_holds` | `(tmp_path)` | — | — |
| `test_stale_worker_fence_holds_after_pr_confirmation` | `(tmp_path)` | — | — |
| `test_moved_candidate_head_holds_before_provider_mutation` | `(tmp_path)` | — | — |
| `test_moved_remote_base_holds_before_provider_mutation` | `(tmp_path)` | — | — |
| `test_remote_base_moving_after_pr_confirmation_holds_before_submit` | `(tmp_path)` | — | — |
| `test_push_destination_and_required_ci_contract_are_enforced` | `(tmp_path)` | — | — |
| `test_multiple_push_urls_are_all_validated_and_only_one_explicit_target_is_used` | `(tmp_path)` | — | — |
| `test_pr_head_is_revalidated_immediately_before_submission` | `(tmp_path)` | — | — |
| `test_existing_pr_head_mismatch_holds` | `()` | — | — |
| `test_existing_fork_head_collision_is_rejected` | `()` | — | — |
| `test_normal_publish_path_uses_real_worker_scoped_workchord_app` | *(async)* `(tmp_path, delivery_store, frozen_working_day, monkeypatch, capsys)` | `@pytest.mark.asyncio` | Only GitHub is represented by a fixture; every WorkChord call hits the app. |
| `test_github_cli_uses_supported_pr_shape_and_exact_draft_argv` | `()` | — | — |
| `test_github_cli_missing_pr_readback_is_actionable` | `()` | — | — |
| `test_github_current_base_uses_exact_remote_ref_lookup` | `()` | — | — |
| `test_internally_consistent_but_obsolete_ci_contract_holds` | `(tmp_path)` | — | — |
| `test_ci_contract_selects_conditional_docs_and_full_jobs` | `(tmp_path)` | — | — |
| `test_the_aggregate_check_is_the_one_the_local_planner_pins` | `()` | — | — |
| `_committed_jobs` | `(docs_only, change = None)` | — | The jobs that a pull request with the committed workflows runs. |
| `_plan_committed_job` | `(spec)` | — | — |
| `test_the_local_planner_plans_every_job_of_the_committed_workflows` | `(docs_only, components)` | `@pytest.mark.parametrize(('docs_only', 'components'), [(False, 11), (True, 2)])` | — |
| `test_the_local_planner_refuses_what_it_does_not_know` | `(change, message)` | `@pytest.mark.parametrize(('change', 'message'), [(lambda steps: steps[2].update(uses='actions/setup-node@' + '0' * 40), 'Unsupported local CI action'), (lambda steps: steps[-1].update({'if': 'failure()'}), 'Unsupported step condition'), (lambda steps: steps[-1].update(env={'WHO': '${{ github.actor }}'}), 'Unsupported local CI expression')])` | — |
| `_committed_classifier_job` | `()` | — | — |
| `test_local_plan_runs_the_committed_classifier_as_a_pull_request_without_a_token` | `()` | — | — |
| `test_local_plan_refuses_unknown_classifier_job_shapes` | `(change, message)` | `@pytest.mark.parametrize(('change', 'message'), [(lambda job: job.update(permissions={'contents': 'write'}), 'Unsupported local CI job permissions'), (lambda job: job.update(permissions='read-all'), 'Unsupported local CI job permissions'), (lambda job: job.update(environment='production'), 'Unsupported local CI job configuration'), (lambda job: job['steps'][1]['env'].update(ACTOR='${{ github.actor }}'), 'Unsupported local CI expression')])` | — |
| `test_local_plan_keeps_the_hosted_token_out_of_other_jobs` | `()` | — | — |
| `test_expired_claim_lease_holds_before_provider_mutation` | `()` | — | — |
| `test_worker_readback_requires_release_of_submitted_generation` | `(claim, released)` | `@pytest.mark.parametrize(('claim', 'released'), [(None, True), ({'task_id': 41, 'claim_generation': 5}, True), ({'task_id': 41, 'claim_generation': 4}, False), ({'task_id': 41, 'claim_generation': 3}, False), ({'task_id': 41}, False)])` | — |
| `test_post_submit_readback_rejects_changed_live_task_and_run` | `()` | — | — |
| `test_wrong_instance_or_actor_holds_before_provider_mutation` | `(tmp_path, field, value, reason)` | `@pytest.mark.parametrize('field,value,reason', [('instance', 'https://wrong.example/api', 'endpoint'), ('actor_id', 99, 'actor')])` | — |
| `test_rest_client_uses_workchord_111_paths_headers_and_submit_schema` | `()` | — | — |
| `test_worker_readback_uses_receipt_assignments_and_claims_not_forbidden_reads` | `()` | — | — |
| `test_coordinator_readback_holds_when_current_task_is_rework_and_uses_admin_header` | `(tmp_path)` | — | — |
| `test_coordinator_reads_a_long_task_history_through_every_page` | `()` | — | — |
| `test_live_task_project_and_iteration_must_match_authorized_destination` | `()` | — | — |
| `test_missing_or_replaced_journaled_pr_holds_without_mutation` | `(tmp_path, changed, lost_submit)` | `@pytest.mark.parametrize('changed', ['absent', 'replaced'])`, `@pytest.mark.parametrize('lost_submit', [True, False])` | — |
| `test_ci_export_requires_independent_retained_receipt_and_exact_artifacts` | `(tmp_path)` | — | — |
| `test_scope_policy_uses_committed_inventory_and_reusable_workflow` | `(tmp_path)` | — | — |
| `test_coordinator_rejects_wrong_effective_endpoint_before_sending_credential` | `(tmp_path, monkeypatch)` | — | — |
| `test_coordinator_rechecks_current_implemented_task` | `(tmp_path, change)` | `@pytest.mark.parametrize('change', ['criterion', 'version', 'progress', 'claim', 'links', 'brief_revision', 'artifact_revision'])` | — |
| `test_verified_resume_rejects_incomplete_receipt_and_worker_drift` | `(tmp_path)` | — | — |
| `test_actual_git_push_uses_authorized_named_remote_across_restarts` | `(tmp_path, monkeypatch)` | — | — |
| `test_incomplete_or_misbound_project_qualification_holds` | `(tmp_path, fault, reason)` | `@pytest.mark.parametrize('fault,reason', [('wrong_source', 'tested candidate source'), ('failed_command', 'failed CI command'), ('wrong_job', 'distinct result'), ('substituted_command', 'committed execution contract'), ('wrong_runtime', 'runtime, dependency or checkout'), ('wrong_scope', 'Executed change scope disagrees'), ('wrong_job_id', 'committed execution contract'), ('wrong_dependency', 'runtime, dependency or checkout'), ('aggregate_command', 'derive from every selected component'), ('missing_job', 'each selected job')])` | — |
| `test_ambiguous_create_with_no_discoverable_pr_never_creates_again` | `(tmp_path)` | — | — |
| `test_invalid_github_lookup_cannot_be_treated_as_no_pr` | `()` | — | — |
| `test_cli_exports_a_real_disposable_database_job` | `(tmp_path)` | — | — |
| `test_completed_qualification_still_requires_side_effect_authorization` | `(tmp_path)` | — | — |
| `test_ci_contract_checks_authorized_target_before_planning_jobs` | `(tmp_path, monkeypatch, capsys)` | — | — |
