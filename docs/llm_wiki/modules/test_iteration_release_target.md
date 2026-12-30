# test_iteration_release_target Module

**Path:** `backend/tests/test_iteration_release_target.py`

## Description

Exercise deployments that read their target back, on a disposable target with real hook processes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `journal_text`, `load_json`, `naming_files_beside` |
| `app.cli.iteration_release` | `AwaitingDecision`, `Context`, `Host`, `StaleOwner`, `TaskReopened`, `_advance`, `_record_decision`, `continue_release`, `validate_plan` |
| `base64` | `base64` |
| `cryptography.hazmat.primitives.asymmetric.ed25519` | `Ed25519PrivateKey` |
| `dataclasses` | `replace` |
| `datetime` | `datetime`, `timezone` |
| `fcntl` | `fcntl` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support` | `delivery_target` |
| `tests.support.host_names` | `HOOKS` |
| `tests.test_iteration_release` | `Provider`, `Server`, `World`, `digest`, `git` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_release.py"]
    n2["backend/tests/support/delivery_target.py"]
    n3["backend/tests/support/host_names.py"]
    n4["backend/tests/support/saved_work.py"]
    n5["backend/tests/test_iteration_delivery.py"]
    n6["backend/tests/test_iteration_delivery_releases.py"]
    n7["backend/tests/test_iteration_release.py"]
    n8["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    n3 --> n0
    n3 --> n1
    n4 --> n0
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n7
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n0
    n7 --> n1
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n7
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/delivery_target.md"
    click n3 "../modules/host_names.md"
    click n4 "../modules/saved_work.md"
    click n5 "../modules/test_iteration_delivery.md"
    click n6 "../modules/test_iteration_delivery_releases.md"
    click n7 "../modules/test_iteration_release.md"
    click n8 "../modules/test_iteration_release_target.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [saved_work](../modules/saved_work.md) |
| Inbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Inbound | [test_iteration_delivery_releases](../modules/test_iteration_delivery_releases.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [delivery_target](../modules/delivery_target.md) |
| Outbound | [host_names](../modules/host_names.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Killed](../entities/test_iteration_release_target_Killed.md) | 37 | `BaseException` | The coordinator process ends here. |
| [Target](../entities/Target.md) | 49 | — | A release cut and authorized for deployment, one host, and the target it deploys to. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `now` | `()` | — | — |
| `install_hook` | `(directory: Path) -> Path` | — | — |
| `target` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `test_every_effect_of_a_release_is_preceded_by_its_own_check_of_the_writer` | `(tmp_path, monkeypatch)` | — | Replace the coordinator at each of its checks in turn: nothing happens after the check that fails. |
| `test_verified_deployment_keeps_backup_rollback_acceptance_and_readback` | `(target)` | — | — |
| `test_restart_adopts_a_hook_whose_reply_was_lost` | `(target, name)` | `@pytest.mark.parametrize('name', ['maintenance', 'deploy', 'acceptance'])` | — |
| `test_restart_repeats_a_hook_once_when_the_target_shows_no_effect` | `(target, name)` | `@pytest.mark.parametrize('name', ['maintenance', 'deploy', 'acceptance'])` | — |
| `test_evidence_alone_does_not_prove_the_effect_of_an_interrupted_hook` | `(target, name)` | `@pytest.mark.parametrize('name', ['maintenance', 'deploy'])` | — |
| `test_second_interruption_needs_a_new_decision` | `(target, name)` | `@pytest.mark.parametrize('name', ['maintenance', 'deploy'])` | — |
| `test_another_host_adopts_a_proven_effect_but_never_repeats_an_unproven_one` | `(target, tmp_path)` | — | — |
| `test_hook_that_outlived_its_runner_blocks_a_restart` | `(target)` | — | — |
| `test_work_that_a_timed_out_hook_left_behind_holds_every_later_hook` | `(target, fault)` | `@pytest.mark.parametrize('fault', ['child', 'detached'])` | — |
| `test_hooks_inherit_the_lock_that_shows_they_still_run` | `(target)` | — | — |
| `test_unreadable_target_is_uncertain_not_empty` | `(target, fault)` | `@pytest.mark.parametrize('fault', ['exit', 'late-exit', 'garbage', 'omits', 'silent', 'hang'])` | — |
| `test_target_answer_with_one_unusable_field_is_uncertain` | `(target, answer)` | `@pytest.mark.parametrize('answer', [{'commit': 'main'}, {'commit': 5}, {'version': ''}, {'version': 12}, {'commit': None}, {'version': None}, {'idle': 'yes'}, {'idle': None}, {'healthy': 1}, {'fence': '15'}, {'fence': '0:1'}, {'fence': 15}, {'deployment_id': 'abc'}, {'deployment_id': 5}, {'backup': 'backup:one'}])` | — |
| `test_plan_with_an_unusable_hook_reference_is_refused` | `(target, change)` | `@pytest.mark.parametrize('change', [{'extra': 1}, {'ref': None}, {'ref': 'Not A Name'}, {'ref': 5}, {'sha256': None}, {'sha256': 'abc'}, {'sha256': 5}, {'args': 'target'}, {'args': [5]}, {'timeout_seconds': 0}, {'timeout_seconds': '60'}, {'timeout_seconds': 1.5}, {'timeout_seconds': 86401}, {'argv': ['/bin/true']}, 5])` | — |
| `test_plan_does_not_mix_the_two_kinds_of_hooks` | `(target)` | — | — |
| `test_first_deployment_needs_an_explicitly_empty_target` | `(target)` | — | — |
| `test_failed_check_stops_delivery` | `(target, faults, effects, message)` | `@pytest.mark.parametrize('faults,effects,message', [({'maintenance': 'exit'}, ['maintenance'], 'failed at the maintenance hook'), ({'maintenance': 'corrupt'}, ['maintenance'], 'failed at the maintenance hook'), ({'maintenance': 'busy'}, ['maintenance'], 'not idle after the backup'), ({'deploy': 'exit'}, ['maintenance'], 'failed at the deploy hook'), ({'deploy': 'other-build'}, ['maintenance', 'deploy'], 'does not run the released build'), ({'deploy': 'unhealthy'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'deploy': 'unhealthy', 'acceptance': 'optimistic'}, ['maintenance', 'deploy', 'acceptance'], 'not healthy'), ({'acceptance': 'wrong-key'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'acceptance': 'unsigned'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'acceptance': 'damaged-signature'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'acceptance': 'leak-and-exit'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'acceptance': 'declined'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'acceptance': 'leak-evidence'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'maintenance': 'leak-evidence'}, ['maintenance'], 'failed at the maintenance hook'), ({'deploy': 'leak-evidence'}, ['maintenance', 'deploy'], 'failed at the deploy hook'), ({'maintenance': 'late-exit'}, ['maintenance'], 'failed at the maintenance hook'), ({'deploy': 'late-exit'}, ['maintenance', 'deploy'], 'failed at the deploy hook'), ({'acceptance': 'late-exit'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook'), ({'maintenance': 'other-deployment'}, ['maintenance'], 'failed at the maintenance hook'), ({'deploy': 'other-deployment'}, ['maintenance', 'deploy'], 'failed at the deploy hook'), ({'acceptance': 'other-deployment'}, ['maintenance', 'deploy', 'acceptance'], 'failed at the acceptance hook')])` | — |
| `test_unusable_evidence_fails_the_attempt_without_naming_a_host_path` | `(target, name, fault)` | `@pytest.mark.parametrize('fault', ['no-evidence', 'not-json', 'list', 'unreadable', 'directory'])`, `@pytest.mark.parametrize('name', ['maintenance', 'deploy', 'acceptance'])` | — |
| `test_path_in_the_repository_is_saved_whole` | `(tmp_path, monkeypatch)` | — | — |
| `test_backup_that_differs_at_readback_stops_the_deploy` | `(target, change)` | `@pytest.mark.parametrize('change', ['sha256', 'reference', 'deployment_id', 'missing'])` | — |
| `test_coordinator_replaced_before_the_deployment_record_writes_nothing_more` | `(target)` | — | — |
| `test_merged_pull_request_that_was_not_observed_on_the_target_holds_for_the_pm` | `(tmp_path, monkeypatch, stage, kind)` | `@pytest.mark.parametrize('kind', ['elsewhere', 'other-branch', 'unread', 'no-commit', 'no-head'])`, `@pytest.mark.parametrize('stage', ['tag', 'provider_release', 'deployment'])` | — |
| `test_busy_target_foreign_build_and_unknown_copy_stop_before_the_backup` | `(target)` | — | — |
| `test_mismatched_hook_build_stops_before_any_hook` | `(target)` | — | — |
| `test_each_hook_file_is_compared_with_its_own_digest` | `(target, changed)` | `@pytest.mark.parametrize('changed', ['target', 'maintenance', 'deploy', 'acceptance'])` | Give every hook its own file and change one: whichever it is, no hook with an effect runs. |
| `test_failed_attempt_keeps_the_build_from_before_it_as_rollback` | `(target)` | — | — |
| `test_replaced_coordinator_cannot_write_or_deploy` | `(target)` | — | — |
| `test_hook_output_keeps_no_credential_or_claim` | `(target)` | — | — |
| `test_restart_cleans_the_output_of_a_hook_its_coordinator_did_not_see_finish` | `(target)` | — | — |
| `test_plan_with_hook_references_refuses_host_paths` | `(target)` | — | — |
| `test_withdrawn_acceptance_or_closed_release_stops_the_deployment` | `(target)` | — | — |
| `test_every_pass_waits_for_the_maintenance_window` | `(tmp_path, monkeypatch)` | — | — |
| `test_window_that_ended_stops_the_next_change_and_the_repeat` | `(tmp_path, monkeypatch, name, before, effects)` | `@pytest.mark.parametrize('name,before,effects', [('maintenance', True, []), ('maintenance', False, ['maintenance']), ('deploy', True, ['maintenance'])])` | — |
| `test_window_that_ended_after_the_deploy_does_not_strand_the_build` | `(tmp_path, monkeypatch, name, before)` | `@pytest.mark.parametrize('name,before', [('deploy', False), ('acceptance', True)])` | — |
| `test_target_refuses_the_fence_of_another_pm_actor` | `(target)` | — | — |
| `test_release_shipped_at_its_tag_still_deploys` | `(tmp_path, monkeypatch)` | — | — |
| `test_reopened_task_stops_each_stage_before_its_effect` | `(tmp_path, monkeypatch, stage)` | `@pytest.mark.parametrize('stage', ['tag', 'provider_release', 'deployment'])` | — |
| `test_task_reopened_during_a_stage_stops_its_effect` | `(tmp_path, monkeypatch, stage)` | `@pytest.mark.parametrize('stage', ['tag', 'provider_release'])` | — |
| `test_task_reopened_between_two_hooks_stops_the_next_one` | `(target, name, effects)` | `@pytest.mark.parametrize('name,effects', [('maintenance', ['maintenance']), ('deploy', ['maintenance', 'deploy'])])` | — |
| `test_task_reopened_after_the_deployment_was_accepted_stops_the_ship` | `(target)` | — | — |
| `test_lost_record_of_an_accepted_deployment_is_written_whatever_changed_since` | `(target, change)` | `@pytest.mark.parametrize('change', ['reopened', 'canceled'])` | — |
| `test_accepted_deployment_is_finished_before_another_attempt` | `(target)` | — | — |
| `test_restart_does_not_adopt_a_backup_that_was_not_verified` | `(target)` | — | — |
| `test_credential_in_the_answer_of_the_target_does_not_reach_the_journal` | `(target)` | — | — |
| `test_existing_evidence_of_an_attempt_is_never_overwritten` | `(target, suffix)` | `@pytest.mark.parametrize('suffix', ['json', 'log'])` | — |
| `test_release_commit_that_left_the_target_branch_is_not_deployed` | `(target)` | — | — |
| `test_build_that_another_party_changes_during_the_deployment_stops_it` | `(target, name, text)` | `@pytest.mark.parametrize('name,text', [('maintenance', 'changed or is not idle after the backup'), ('deploy', 'does not run the released build'), ('acceptance', 'does not run the released build')])` | — |
| `test_target_that_is_not_ready_after_the_acceptance_is_not_shipped` | `(target, state)` | `@pytest.mark.parametrize('state', [{'idle': False}, {'healthy': False}])` | — |
| `test_result_of_a_hook_is_saved_before_the_target_is_read_again` | `(target)` | — | — |
| `dies` | `(*args, **kwargs)` | — | — |
| `killed_in` | `(target, name)` | — | End the coordinator at the start of one of its steps, and return what its journal holds then. |
| `test_journal_holds_each_reading_and_decision_before_the_next_step` | `(tmp_path, monkeypatch)` | — | — |
| `test_ship_found_at_the_server_is_recorded_before_anything_else` | `(tmp_path, monkeypatch)` | — | — |
| `test_reopened_task_is_recognised_by_the_cut_of_its_own_journal` | `(target)` | — | — |
| `test_hook_that_cannot_be_started_fails_the_attempt` | `(target)` | — | — |
| `test_merge_that_the_release_commit_holds_needs_no_new_cut` | `(tmp_path, monkeypatch)` | — | — |
| `test_merges_that_the_cut_compared_are_not_compared_again` | `(target)` | — | — |
| `test_deployment_record_that_differs_from_the_accepted_one_holds_the_ship` | `(target, field, value)` | `@pytest.mark.parametrize('field,value', [('release_id', 11), ('project_id', 8), ('environment', 'other'), ('source_revision', '9' * 40), ('acceptance_decision', 'rejected'), ('receipt_digest', '9' * 64), ('recovery_point_reference', 'backup:other'), ('deployed_at', '2020-01-01T00:00:00Z')])` | — |
| `test_provider_write_without_an_answer_is_read_back_and_not_repeated` | `(tmp_path, monkeypatch, error)` | `@pytest.mark.parametrize('error', [subprocess.TimeoutExpired('gh', 60), OSError('gh'), httpx.ReadTimeout('no answer')])` | — |
| `test_release_that_a_newer_copy_shipped_at_the_same_time_is_recognised` | `(target, status)` | `@pytest.mark.parametrize('status', ['shipped', 'building'])` | — |
| `before` | `(target, stage)` | — | Go back to just before one stage; its decision stays recorded. |
| `holds_for` | `(target, owner, action, text)` | — | — |
| `test_canceled_release_stops_each_stage_before_its_effect` | `(tmp_path, monkeypatch, stage)` | `@pytest.mark.parametrize('stage', ['tag', 'provider_release', 'deployment'])` | — |
| `test_release_canceled_during_a_stage_stops_its_effect` | `(tmp_path, monkeypatch, stage, read)` | `@pytest.mark.parametrize('stage,read', [('tag', 'tag'), ('provider_release', 'release')])` | — |
| `test_release_canceled_during_a_hook_stops_the_next_one` | `(target, name, effects)` | `@pytest.mark.parametrize('name,effects', [('maintenance', ['maintenance']), ('deploy', ['maintenance', 'deploy'])])` | — |
| `test_canceled_or_replaced_task_stops_the_next_effect` | `(target, change)` | `@pytest.mark.parametrize('change', [{'displayed_state': 'canceled'}, {'displayed_state': 'superseded'}])` | — |
| `test_replaced_coordinator_writes_nothing_at_the_provider` | `(tmp_path, monkeypatch, stage)` | `@pytest.mark.parametrize('stage', ['tag', 'provider_release'])` | — |
| `test_webhook_that_ships_at_the_provider_release_holds_for_the_pm` | `(tmp_path, monkeypatch)` | — | — |
| `test_lost_reply_of_a_provider_or_server_write_is_read_back` | `(tmp_path, monkeypatch, ship_at, step)` | `@pytest.mark.parametrize('ship_at,step', [('deployment', 'tag'), ('deployment', 'release'), ('deployment', 'record'), ('deployment', 'ship'), ('provider_release', 'ship'), ('tag', 'ship')])` | — |
| `leaked` | `(target)` | — | — |
| `test_next_pass_cleans_an_interrupted_hook_before_any_hold` | `(target, fault, mode, hold)` | `@pytest.mark.parametrize('fault,mode', [('leak', None), ('leak-evidence', None), ('leak-evidence', 292)])`, `@pytest.mark.parametrize('hold', ['reopened', 'canceled', 'undecided', 'other-plan'])` | — |
| `test_output_of_a_hook_that_ends_during_the_pass_is_cleaned_before_the_next_hook` | `(target)` | — | — |
| `test_replaced_coordinator_does_not_touch_the_output_of_a_hook` | `(target)` | — | — |
| `test_acceptance_that_carried_a_credential_is_repeated_not_adopted` | `(target)` | — | — |
| `test_output_that_cannot_be_checked_goes_to_the_operator` | `(target)` | — | — |
| `test_ship_that_landed_before_a_person_took_it_back_is_not_repeated` | `(tmp_path, monkeypatch, ship_at, holds)` | `@pytest.mark.parametrize('ship_at,holds', [('deployment', False), ('tag', True)])` | — |
| `test_output_of_a_running_hook_is_left_alone` | `(target)` | — | — |
| `test_accepted_evidence_keeps_the_bytes_its_digest_names` | `(target)` | — | — |
| `test_ordinary_values_stay_in_the_output` | `(target)` | — | — |
| `test_credential_that_only_the_profile_names_is_removed_from_the_output` | `(target)` | — | — |
| `test_backup_evidence_counts_only_when_every_field_is_right` | `(change)` | `@pytest.mark.parametrize('change', [{'verified': False}, {'verified': 'true'}, 'sha256', 'reference', 'verified', {'deployment_id': '0' * 64}, {'sha256': None}, {'sha256': 'abc'}, {'reference': None}, {'reference': 'not a reference'}, {'reference': 'backup:password-1'}, None])` | — |
| `test_unreadable_task_journal_is_named_without_its_directory` | `(target)` | — | — |
| `test_release_journal_that_was_damaged_since_it_was_read_is_not_overwritten` | `(target)` | — | — |
| `test_task_without_a_displayed_state_is_named_by_its_status` | `(target)` | — | — |
| `test_failed_task_read_stops_the_release` | `(target)` | — | — |
