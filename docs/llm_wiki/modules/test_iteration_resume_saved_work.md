# test_iteration_resume_saved_work Module

**Path:** `backend/tests/test_iteration_resume_saved_work.py`

## Description

How `deliver` resumes saved work with a decision, and how it goes on after a lost answer, against a stand-in WorkChord.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_recovery` |
| `app.cli.iteration_ci` | `digest`, `load_json` |
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `activate`, `tick` |
| `app.services.pm_harness_service` | `INSTALLATION_PREFIX` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sys` | `sys` |
| `tests.support.host_names` | `toml` |
| `tests.support.saved_work` | `RUNTIME`, `WORKER`, `SavedWorld`, `refusal`, `said` |
| `tests.test_iteration_coordinator` | `workspace` |
| `tests.test_iteration_delivery` | `fleet` |
| `tests.test_iteration_release` | `commit`, `git` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n2["backend/app/cli/iteration_recovery.py"]
    n3["backend/app/services/pm_harness_service.py"]
    n4["backend/app/utils/time.py"]
    n5["backend/tests/support/host_names.py"]
    n6["backend/tests/support/saved_work.py"]
    n7["backend/tests/test_iteration_coordinator.py"]
    n8["backend/tests/test_iteration_delivery.py"]
    n9["backend/tests/test_iteration_release.py"]
    n10["backend/tests/test_iteration_resume_saved_work.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n3 --> n4
    n5 --> n0
    n6 --> n0
    n6 --> n4
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n7 --> n1
    n7 --> n3
    n8 --> n0
    n8 --> n1
    n8 --> n5
    n8 --> n9
    n9 --> n0
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n5
    n10 --> n6
    n10 --> n7
    n10 --> n8
    n10 --> n9
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_recovery.md"
    click n3 "../modules/pm_harness_service.md"
    click n4 "../modules/time.md"
    click n5 "../modules/host_names.md"
    click n6 "../modules/saved_work.md"
    click n7 "../modules/test_iteration_coordinator.md"
    click n8 "../modules/test_iteration_delivery.md"
    click n9 "../modules/test_iteration_release.md"
    click n10 "../modules/test_iteration_resume_saved_work.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [iteration_recovery](../modules/iteration_recovery.md) |
| Outbound | [pm_harness_service](../modules/pm_harness_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [host_names](../modules/host_names.md) |
| Outbound | [saved_work](../modules/saved_work.md) |
| Outbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |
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
| `lose` | `(world, name, *, committed, times = 1)` | — | Lose the answer to a write: before WorkChord saw it, or after it was recorded. |
| `answer_once` | `(world, name, response)` | — | — |
| `test_a_decision_resumes_the_attempt_once` | `(world)` | — | — |
| `test_one_wrong_value_makes_a_decision_not_current` | `(world, name, value, named)` | `@pytest.mark.parametrize('name,value,named', [('task_version', 4, 'task_version'), ('run_id', 7, 'run_id'), ('commit', 'c' * 40, 'commit'), ('assessment_id', 1, 'assessment_id'), ('actor_id', 18, 'actor_id'), ('model', 'other', 'model'), ('reviewer_profile_id', 1, 'reviewer_profile_id'), ('runtime', '', 'runtime'), ('checkout', 'not_seen', 'checkout'), ('action', 'github.pull_request.merge', 'action'), ('authorized', False, 'authorized'), ('conflicts', None, 'conflicts'), ('decided_by', ' ', 'decided_by'), ('runtime', ..., 'runtime'), ('authorized', 'yes', 'authorized')])` | — |
| `test_two_decisions_for_one_task_hold` | `(world)` | — | — |
| `test_a_decision_that_cannot_belong_here_stops_the_pass` | `(world, change, owner)` | `@pytest.mark.parametrize('change,owner', [({'instance': 'https://else.example.test'}, 'pm'), ({'project_id': 4}, 'pm'), (None, 'release approver')])` | — |
| `test_the_reason_is_stored_as_it_was_written` | `(world, reason, taken)` | `@pytest.mark.parametrize('reason,taken', [('Продолжить, «без спешки»', True), ('я' * 2000, True), ('x' * 7900, False)])` | — |
| `test_a_checkout_that_nobody_sees_has_to_be_named` | `(world)` | — | — |
| `test_conflicts_with_the_target_have_to_be_named` | `(world)` | — | — |
| `adapter` | `(world, body)` | — | — |
| `test_the_session_of_the_runtime_changes_nothing_but_the_note` | `(world, body, session, shown)` | `@pytest.mark.parametrize('body,session,shown', [('import json, sys; json.load(sys.stdin); print(json.dumps({"resumable": True}))', 'private-session-7', 'resumable'), ('print(\'{"resumable": false}\')', 'private-session-7', 'gone'), ('raise SystemExit(3)', 'private-session-7', 'gone'), (None, 'private-session-7', None), ('print(\'{"resumable": true}\')', None, None)], ids=['resumable', 'gone', 'fails', 'queue', 'no session'])` | — |
| `test_another_runtime_is_recorded_and_needs_an_entry` | `(world)` | — | — |
| `test_a_run_without_a_runtime_needs_one_in_the_decision` | `(world)` | — | — |
| `test_the_execute_stage_has_to_be_in_each_list` | `(world, text, owner)` | `@pytest.mark.parametrize('text,owner', [('\nauthorized_stages', 'instance profile owner'), ('\nrequested_stages', 'instance profile owner'), (None, 'host owner')])` | — |
| `test_the_right_to_write_is_checked_before_the_requeue` | `(world)` | — | — |
| `test_a_lost_answer_to_the_requeue_is_read_back` | `(world, committed)` | `@pytest.mark.parametrize('committed', [False, True])` | — |
| `test_a_repeated_requeue_is_the_same_request` | `(world)` | — | — |
| `test_another_host_goes_on_with_the_decision_alone` | `(world)` | — | — |
| `test_a_refused_requeue_has_one_line_and_is_not_repeated` | `(world, response, action, owner, code)` | `@pytest.mark.parametrize('response,action,owner,code', [(refusal(409, 'task_version_conflict'), 'retry_readback', 'coordinator', 'task_version_conflict'), (refusal(409, 'agent_state_conflict'), 'retry_readback', 'coordinator', 'agent_state_conflict'), (httpx.Response(500, json={}), 'retry_readback', 'coordinator', None), (refusal(401, 'x'), 'check_access', 'operator', None), (refusal(403, 'x'), 'check_access', 'operator', None), (refusal(400, 'agent_validation_error'), 'resolve_refusal', 'pm', 'HTTP 400 (agent_validation_error)'), (refusal(404, 'agent_resource_not_found'), 'resolve_refusal', 'pm', 'HTTP 404 (agent_resource_not_found)'), (httpx.Response(422, json={'detail': [{'msg': 'a private text'}]}), 'resolve_refusal', 'pm', 'HTTP 422 (no code)'), (refusal(409, 'recovery_supervision_unavailable'), 'resolve_refusal', 'pm', 'HTTP 409 (recovery_supervision_unavailable)')])` | — |
| `test_an_answer_for_other_work_stops_further_requeues` | `(world)` | — | — |
| `test_a_replaced_writer_sends_nothing` | `(world)` | — | — |
| `test_a_change_between_the_two_readings_stops_the_requeue` | `(world, change, action, owner)` | `@pytest.mark.parametrize('change,action,owner', [(lambda w: w.edit(41, priority=2), 'refresh_assessment', 'pm'), (lambda w: commit(w.tree, 'later.txt'), 'settle_branch', 'pm'), (lambda w: w.actor(17).update(queue_revision=9), 'refresh_selection', 'pm'), (lambda w: w.pulls[0].update(headRefOid=w.other), 'reconcile_pull_request', 'pm'), (lambda w: w.move_target(), 'refresh_selection', 'pm')], ids=['priority', 'branch', 'reviewer queue', 'draft', 'target'])` | — |
| `test_the_two_later_writes_are_read_back` | `(world, name, committed)` | `@pytest.mark.parametrize('name,committed', [('routing-assessment', False), ('routing-assessment', True), ('routing-preview', False), ('routing-preview', True)])` | — |
| `test_a_refused_later_write_has_its_line_and_the_assignment_stays` | `(world, name, response, action, owner, text)` | `@pytest.mark.parametrize('name,response,action,owner,text', [('routing-assessment', refusal(409, 'routing_assessment_conflict'), 'refresh_assessment', 'pm', 'HTTP 409 (routing_assessment_conflict)'), ('routing-assessment', refusal(403, 'x'), 'check_access', 'operator', 'assessment'), ('routing-preview', refusal(409, 'routing_assessment_stale'), 'review_routing_preview', 'pm', 'HTTP 409 (routing_assessment_stale)'), ('routing-preview', refusal(403, 'x'), 'check_access', 'operator', 'execution preview')])` | — |
| `excluded` | `(*rows, count = None)` | — | — |
| `test_when_a_recorded_preview_is_good` | `(facts, good)` | `@pytest.mark.parametrize('facts,good', [({'recommended_actor_id': 18}, True), ({'recommended_actor_id': 18, **excluded((17, 47, ['actor_role_incompatible']), count=1)}, True), ({'recommended_actor_id': 18, **excluded((WORKER, 46, ['required_skill_missing']), count=1)}, False), ({'recommended_actor_id': 18, **excluded((WORKER, 99, ['required_skill_missing']), count=1)}, True), ({'recommended_actor_id': 18, **excluded((17, 47, ['actor_role_incompatible']), count=20)}, False), ({'recommended_actor_id': WORKER, **excluded((17, 47, ['actor_role_incompatible']), count=20)}, True), ({'recommended_actor_id': WORKER, 'hard_blocker_codes': ['task_composite']}, False)], ids=['nobody excluded', 'another excluded', 'excluded', 'another model', 'list cut', 'recommended', 'blocked'])` | — |
| `test_a_worker_that_ranks_second_needs_one_preview` | `(world)` | — | — |
| `test_a_refused_preview_is_asked_again_when_its_cause_is_gone` | `(world)` | — | — |
| `test_a_preview_is_asked_for_three_times_at_most` | `(world)` | — | — |
| `requeued` | `(world)` | — | A decision that was used, with the assignment it made. |
| `test_a_change_after_the_requeue_is_not_carried_over` | `(world)` | — | — |
| `test_an_assignment_that_waits_names_what_it_waits_for` | `(world)` | — | — |
| `test_an_unreadable_history_is_read_again_in_the_next_pass` | `(world)` | — | — |
| `test_only_the_named_assessment_is_carried` | `(world)` | — | — |
| `test_what_became_of_a_used_decision` | `(world)` | — | — |
| `test_a_worker_that_began_before_the_preview_is_named` | `(world)` | — | — |
| `test_the_state_in_the_list_comes_before_a_used_decision` | `(world)` | — | — |
| `test_a_requeue_by_hand_is_not_prepared_by_an_old_decision` | `(world)` | — | — |
| `test_a_decision_for_work_that_waits_no_longer_is_dropped` | `(world, status, change)` | `@pytest.mark.parametrize('status,change', [('postponed', {}), ('active', {'canceled_at': '2026-01-01T00:00:00Z'})])` | — |
| `test_one_hold_stops_no_other_task` | `(world, numbers, worker, taken)` | `@pytest.mark.parametrize('worker,taken', [(WORKER, False), (18, True)])`, `@pytest.mark.parametrize('numbers', [(41, 42, 43), (43, 41, 42)], ids=['hold last', 'hold first'])` | — |
| `seal_of` | `(world, number)` | — | — |
| `test_each_hold_leaves_the_other_task_alone` | `(world, hold)` | `@pytest.mark.parametrize('hold', HOLDS)` | — |
| `test_planned_work_goes_on_when_the_team_is_free` | *(async)* `()` | — | The coordinator that gives out planned work leaves saved work alone and waits for the resumed attempt. |
| `test_a_live_claim_names_the_end_of_its_lease` | `(world)` | — | — |
