# test_iteration_saved_work Module

**Path:** `backend/tests/test_iteration_saved_work.py`

## Description

What `deliver` says about tasks that wait in the recovery list, against a stand-in WorkChord and a real repository.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_recovery` |
| `app.services` | `agent_work_service` |
| `ast` | `ast` |
| `datetime` | `date`, `timedelta` |
| `httpx` | `httpx` |
| `inspect` | `inspect` |
| `itertools` | `product` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `tests.support.saved_work` | `REVIEWER`, `WORKER`, `SavedWorld`, `said` |
| `tests.test_iteration_delivery` | `fleet` |
| `tests.test_iteration_release` | `commit`, `git` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_recovery.py"]
    n1["backend/app/services/agent_work_service.py"]
    n2["backend/tests/support/saved_work.py"]
    n3["backend/tests/test_iteration_delivery.py"]
    n4["backend/tests/test_iteration_release.py"]
    n5["backend/tests/test_iteration_saved_work.py"]
    n2 --> n3
    n2 --> n4
    n3 --> n4
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/agent_work_service.md"
    click n2 "../modules/saved_work.md"
    click n3 "../modules/test_iteration_delivery.md"
    click n4 "../modules/test_iteration_release.md"
    click n5 "../modules/test_iteration_saved_work.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_recovery](../modules/iteration_recovery.md) |
| Outbound | [agent_work_service](../modules/agent_work_service.md) |
| Outbound | [saved_work](../modules/saved_work.md) |
| Outbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(fleet)` | `@pytest.fixture` | — |
| `tomorrow` | `(days = 1)` | — | — |
| `settle` | `(coroutine)` | — | Run a coroutine that waits for nothing. |
| `test_each_set_of_recovery_codes_has_one_meaning` | `()` | — | — |
| `test_each_combination_of_facts_has_one_line` | `()` | — | The first fact that is not good decides. The later ones are not read, so each combination of them is covered. |
| `test_an_entry_without_saved_work_names_who_acts` | `(world, codes, facts, action, owner, when)` | `@pytest.mark.parametrize('codes,facts,action,owner,when', [(['live_verification_assignment_present'], {}, 'finish_verification', 'pm', 'When the verification has ended or was canceled'), (['rework_worker_mismatch'], {'rework_handoff': {'owner_role': 'pm', 'owner_actor_id': 15, 'reason_codes': ['rework_worker_mismatch']}}, 'follow_rework', 'pm', 'When the named reasons are gone'), (['resolved_execution_inconsistent'], {}, 'requeue_by_hand', 'pm', 'Now'), (['a_new_code'], {}, 'reconcile', 'pm', 'When the recovery state is clear'), (['active_execution_inconsistent', 'claim_missing_expired_or_unauthorized'], {}, 'release_attempt', 'pm', 'Now'), (['execution_interrupted'], {}, 'release_attempt', 'pm', 'Now'), (['pending_recovery_signal', 'released_without_owner'], {}, 'requeue_by_hand', 'pm', 'Now')])` | — |
| `test_a_host_with_a_waiting_task_is_no_longer_complete` | `(world)` | — | — |
| `test_a_pm_without_the_right_to_read_changes_nothing` | `(world)` | — | — |
| `test_an_unreadable_list_is_one_row_and_never_a_part_of_it` | `(world, case)` | `@pytest.mark.parametrize('case', ['second page', 'no object'])` | — |
| `test_an_entry_without_a_field_hides_no_other` | `(world)` | — | — |
| `test_everything_proven_ends_with_a_proposal` | `(world)` | — | — |
| `test_an_estimate_that_proves_no_commit_holds` | `(world, saved, action, when, text)` | `@pytest.mark.parametrize('saved,action,when,text', [({'kind': 'draft', 'evidence_revision': 'd' * 64}, 'requeue_by_hand', 'Now', 'nothing can be compared'), ({'kind': 'unclassified', 'evidence_revision': None, 'estimate_state': 'never_reviewed'}, 'review_saved_work', 'When the estimate is recorded', 'never_reviewed'), ({'evidence_revision': 'e' * 64}, 'requeue_by_hand', 'Now', 'no 40-digit commit'), ({'estimate_state': 'review_required', 'review_reason': 'basis_changed', 'previous_hours': 3.5}, 'review_saved_work', 'When the estimate is recorded', 'basis_changed; 3.5 hours were recorded')])` | — |
| `test_the_seal_has_to_list_the_commit_or_none` | `(world, seal, action)` | `@pytest.mark.parametrize('seal,action', [(['https://github.com/acme/demo/commit/' + 'a' * 40], 'review_saved_work'), (['https://github.com/else/where/commit/{head}'], 'review_saved_work'), ([], 'authorize_recovery')])` | — |
| `test_a_run_that_differs_from_its_seal_holds` | `(world, field, value)` | `@pytest.mark.parametrize('field,value', [('status', 'running'), ('task_id', 40), ('claim_generation', 2), ('actor_id', 18)])` | — |
| `test_an_unreadable_run_is_read_again_in_the_next_pass` | `(world)` | — | — |
| `test_changes_beside_the_commit_hold` | `(world)` | — | — |
| `test_a_commit_or_repository_that_is_not_here_holds` | `(world)` | — | — |
| `test_a_commit_on_the_target_or_below_newer_ones_holds` | `(world)` | — | — |
| `test_newer_commits_have_to_be_moved_aside` | `(world)` | — | — |
| `test_newer_commits_at_the_remote_count_too` | `(world)` | — | — |
| `remote_case` | `(world, case)` | — | The remote as the ended attempt, or somebody after it, left it. |
| `test_the_branch_and_its_pull_requests` | `(world, case, action)` | `@pytest.mark.parametrize('case,action', [(('linked', 'draft'), 'authorize_recovery'), (('linked', 'earlier'), 'authorize_recovery'), (('linked', 'other line'), 'reconcile_pull_request'), (('linked', 'closed'), 'reconcile_pull_request'), (('linked', 'two'), 'reconcile_pull_request'), (('linked', 'ready'), 'reconcile_pull_request'), (('linked', 'merged'), 'requeue_by_hand'), (('linked', 'squashed'), 'requeue_by_hand'), (('linked', 'merged earlier', 'before'), 'authorize_recovery'), (('linked', 'unknown head'), 'reconcile_pull_request'), (('unlinked', 'closed'), 'reconcile_pull_request'), (('unlinked', 'ready'), 'reconcile_pull_request'), (('unlinked', 'draft'), 'authorize_recovery'), (('unlinked', 'merged earlier', 'work-41'), 'reconcile_pull_request'), (('linked', 'two branches'), 'reconcile_pull_request')], ids=lambda value: ' '.join(value) if isinstance(value, tuple) else value)` | — |
| `test_an_unreadable_remote_is_read_again_in_the_next_pass` | `(world, name)` | `@pytest.mark.parametrize('name', ['current_base', 'default_branch', 'remote_head', 'pull_requests'])` | — |
| `test_the_repository_profile_names_the_target` | `(world)` | — | — |
| `test_a_blocked_task_holds` | `(world)` | — | — |
| `test_an_open_prerequisite_is_named` | `(world)` | — | — |
| `test_plan_and_dates_are_checked` | `(world, change, action, owner, at)` | `@pytest.mark.parametrize('change,action,owner,at', [(lambda w: w.project.update(status='on_hold'), 'check_project', 'pm', None), (lambda w: w.iteration.update(closed_on='2026-01-01'), 'check_iteration', 'pm', None), (lambda w: w.iteration.update(start_date=tomorrow(9)), 'outside_iteration', 'pm', tomorrow(9)), (lambda w: w.tasks[41].update(min_start_date=tomorrow()), 'resolve_task_blockers', 'pm', tomorrow()), (lambda w: w.views['/agent/capabilities']['model_aware_routing'].update(configured_mode='enforced', effective_mode='enforced'), 'check_routing_contract', 'operator', None)], ids=['project', 'closed', 'early', 'start date', 'routing'])` | — |
| `test_a_failed_check_keeps_its_reason_and_owner` | `(world, change, action, owner)` | `@pytest.mark.parametrize('change,action,owner', [(lambda w: w.tasks[41].update(waiting_on=['owner']), 'await_owner_approval', 'owner'), (lambda w: w.assessments[41][0].update(task_version=4), 'refresh_assessment', 'pm'), (lambda w: w.views['/agent/planning/iterations/9/readiness'].update(risk_count=1), 'review_plan', 'pm'), (lambda w: w.actor(WORKER).update(queued_assignments=1), 'finish_current_work', 'worker'), (lambda w: w.member(REVIEWER).update(last_seen_at='2026-01-01T00:00:00+00:00'), 'reconnect_runtime', 'verifier'), (lambda w: w.tasks[41].update(feasibility_codes=['required_skill_missing']), 'check_independent_reviewer', 'verifier'), (lambda w: w.tasks[41].update(feasibility_codes=['reviewer_profile_mismatch']), 'check_routing_independence', 'verifier')], ids=['approval', 'assessment', 'plan', 'worker busy', 'reviewer away', 'reviewer skill', 'other reviewer'])` | — |
| `test_other_work_of_the_team_does_not_hold` | `(world)` | — | — |
| `test_a_limit_names_its_end_or_a_new_reading` | `(world, change, at, when)` | `@pytest.mark.parametrize('change,at,when', [(lambda row: row.update(available_units='0', status='available', observation={'state': 'exhausted', 'expires_at': '2099-01-05T00:00:00Z'}), '2099-01-05T00:00:00Z', 'When the limit ends'), (lambda row: row.update(observation={'state': 'paused', 'expires_at': '2099-01-02T00:00:00Z'}), '2099-01-02T00:00:00Z', 'When the limit ends'), (lambda row: row.update(observation={'state': 'reset', 'expires_at': None}), None, 'After a new reading of the quota')], ids=['week', 'session', 'after a session'])` | — |
| `test_an_old_journal_names_the_same_step` | `(world)` | — | — |
| `test_what_a_pass_shows_holds_no_path` | `(world)` | — | — |
