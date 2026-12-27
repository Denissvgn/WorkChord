# test_iteration_delivery_releases Module

**Path:** `backend/tests/test_iteration_delivery_releases.py`

## Description

Exercise which accepted work counts as deployed, over several releases, tasks and passes of one host.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `load_json` |
| `fcntl` | `fcntl` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `tests.support.host_names` | `REVIEWS` |
| `tests.test_iteration_delivery` | `DONE`, `fleet` |
| `tests.test_iteration_release` | `closed_task`, `commit`, `git` |
| `tests.test_iteration_release_target` | `SECRET`, `Killed`, `now` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_release.py"]
    n3["backend/tests/support/host_names.py"]
    n4["backend/tests/test_iteration_delivery.py"]
    n5["backend/tests/test_iteration_delivery_releases.py"]
    n6["backend/tests/test_iteration_release.py"]
    n7["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n6
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/host_names.md"
    click n4 "../modules/test_iteration_delivery.md"
    click n5 "../modules/test_iteration_delivery_releases.md"
    click n6 "../modules/test_iteration_release.md"
    click n7 "../modules/test_iteration_release_target.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [host_names](../modules/host_names.md) |
| Outbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [test_iteration_release_target](../modules/test_iteration_release_target.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `step` | `(row)` | — | — |
| `releases` | `(result)` | — | — |
| `deliveries` | `(result)` | — | — |
| `ship` | `(fleet, host = None)` | — | — |
| `count_reads` | `(fleet, part)` | — | Count the server reads of one kind from now on. |
| `refuse` | `(fleet, part, *, after = 0)` | — | Let the server fail every read of one path, after the first ones answered. |
| `journal_of_another_attempt` | `(fleet, host, merge)` | — | — |
| `test_work_accepted_after_the_ship_stays_outstanding` | `(fleet, journaled)` | `@pytest.mark.parametrize('journaled', [False, True])` | — |
| `test_next_release_delivers_the_reworked_task_only_once_it_is_deployed` | `(fleet)` | — | — |
| `two_tasks` | `(fleet, host)` | — | — |
| `test_server_that_shows_no_displayed_state_is_understood` | `(fleet)` | — | — |
| `test_all_tasks_of_one_release_are_deployed_and_a_repeat_writes_nothing` | `(fleet)` | — | — |
| `test_reopened_task_holds_its_release_and_its_siblings_stay_outstanding` | `(fleet)` | — | — |
| `test_second_pull_request_merged_after_the_cut_stops_the_release` | `(fleet)` | — | — |
| `unlink` | `(fleet)` | — | — |
| `foreign_pull_request` | `(fleet)` | — | — |
| `other_merge` | `(fleet)` | — | The supervisor state of a delivery that was merged elsewhere. |
| `other_link` | `(fleet, provider = 'github', **facts)` | — | A link that is no merged pull request. |
| `pull_request_of_another_branch` | `(fleet)` | — | — |
| `test_completed_release_is_history` | `(fleet, change)` | `@pytest.mark.parametrize('change', [lambda f: f.world.server.releases[10].update(task_ids=[2, 3]), lambda f: f.world.server.releases[10].update(version='1.2.1'), lambda f: f.world.server.releases[10].update(status='canceled'), lambda f: f.world.server.releases[10].update(status='building'), lambda f: f.world.server.releases[10].update(shipped_at='2026-12-01T00:00:00Z'), lambda f: f.world.server.releases.pop(10), lambda f: refuse(f, '/releases/10'), lambda f: f.world.server.tasks[1]['external_links'][0]['metadata_json'].update(status_refresh_error='GitHub is unavailable'), lambda f: f.world.server.tasks[1]['external_links'][0]['metadata_json'].update(merge_commit_sha=None), lambda f: setattr(f.world.provider, 'target_contains', lambda *args: pytest.fail('compared again')), foreign_pull_request, pull_request_of_another_branch, unlink, lambda f: f.target.fault(target='garbage'), lambda f: f.world.server.tasks[1]['external_links'].append({'provider': 'github', 'url': 'x', 'metadata_json': None}), lambda f: other_link(f, provider='gitlab'), lambda f: other_link(f, github_type='issue'), lambda f: other_link(f, merged=False), lambda f: f.first.task_journal(name='maintenance', base='maintenance', pr={'url': 'https://github.com/acme/other/pull/9', 'number': 9}, supervisor=other_merge(f))], ids=['task-list', 'version', 'canceled', 'building', 'shipped-at', 'missing', 'outage', 'refresh-error', 'no-merge-commit', 'no-comparison', 'foreign-pull-request', 'other-branch', 'links-removed', 'unreadable-target', 'link-without-facts', 'another-provider', 'another-kind', 'not-merged', 'journal-of-another-branch'])` | — |
| `test_changed_plan_of_a_completed_release_is_refused` | `(fleet)` | — | — |
| `test_task_that_no_plan_lists_stays_outstanding_until_one_does` | `(fleet)` | — | — |
| `test_outstanding_task_names_the_release_that_waits_for_it` | `(fleet)` | — | — |
| `test_task_without_a_known_merge_is_never_deployed` | `(fleet)` | — | — |
| `test_acceptance_after_the_ship_waits_for_a_later_release_that_lists_the_task` | `(fleet)` | — | — |
| `test_release_that_shipped_before_the_first_acceptance_does_not_matter` | `(fleet)` | — | — |
| `test_task_canceled_after_its_deployment_needs_no_delivery` | `(fleet, state)` | `@pytest.mark.parametrize('state', ['canceled', 'superseded'])` | — |
| `test_one_finished_release_has_to_hold_every_merge` | `(fleet)` | — | — |
| `test_merge_that_only_a_journal_records_still_counts` | `(fleet)` | — | — |
| `test_merged_pull_request_without_a_known_commit_keeps_the_task_outstanding` | `(fleet)` | — | — |
| `test_unproven_merge_is_not_reported_as_deployed_while_the_provider_is_down` | `(fleet)` | — | — |
| `with_cleanup` | `(fleet, host, *more)` | — | Task 1 owns a local branch in this host's checkout, still at its merged head. |
| `branches` | `(host)` | — | — |
| `test_pending_cleanup_does_not_make_a_deployed_task_outstanding` | `(fleet, state)` | `@pytest.mark.parametrize('state', ['active', 'closed', 'canceled'])` | — |
| `test_cleanup_after_rework_leaves_a_moved_branch` | `(fleet)` | — | — |
| `test_replaced_coordinator_removes_nothing` | `(fleet)` | — | — |
| `of_another_pm` | `(fleet, host)` | — | — |
| `changed_plan` | `(fleet, host)` | — | — |
| `provider_timeout` | `(name)` | — | — |
| `test_hold_names_the_owner_of_its_present_cause` | `(fleet, change, authorized, expected, text)` | `@pytest.mark.parametrize('change,authorized,expected,text', [(lambda f, h: refuse(f, '/auth/me', after=1), False, ('reconcile_and_resume', 'coordinator'), 'HTTP 503'), (lambda f, h: refuse(f, '/releases/10'), False, ('reconcile_and_resume', 'coordinator'), 'HTTP 503'), (of_another_pm, False, ('reconcile', 'operator'), 'PM actor 99'), (changed_plan, False, ('reconcile', 'coordinator'), 'different plan'), (provider_timeout('current_base'), True, ('reconcile_and_resume', 'coordinator'), 'Read unavailable')])` | — |
| `test_provider_timeout_at_an_earlier_stage_names_the_coordinator` | `(fleet, name, stage)` | `@pytest.mark.parametrize('name,stage', [('current_base', 'cut'), ('commit_checks', 'cut'), ('tag', 'tag'), ('current_base', 'tag'), ('target_contains', 'tag')])` | — |
| `test_text_from_outside_is_replaced_by_its_facts` | `(fleet, error, facts)` | `@pytest.mark.parametrize('error,facts', [(lambda path: subprocess.TimeoutExpired(['git', '-C', path, 'fetch'], 60), 'git -C: no result after 60 seconds'), (lambda path: subprocess.CalledProcessError(128, ['gh', 'api', path], stderr=f'cannot read {path}'), 'gh api: exit code 128'), (lambda path: subprocess.CalledProcessError(3, [f'{path}/a tool', path]), 'a command: exit code 3'), (lambda path: FileNotFoundError(2, 'No such file or directory', path), 'FileNotFoundError ENOENT'), (lambda path: OSError(f'cannot use {path}'), 'OSError'), (lambda path: httpx.ConnectError(f'no route from {path}'), 'ConnectError'), (lambda path: httpx.ReadTimeout(path, request=httpx.Request('GET', 'http://127.0.0.1:9/api/tasks/1?q=1')), 'ReadTimeout at /api/tasks/1')])` | — |
| `test_unreadable_file_is_shown_with_its_path_and_saved_by_its_purpose` | `(fleet)` | — | — |
| `test_own_text_is_saved_and_shown_without_a_change` | `(fleet, cause)` | `@pytest.mark.parametrize('cause', ['server route', 'pull request', 'branch', 'check'])` | A route, an address, a branch and a check name can look like a path and are none of this host. |
| `test_finished_release_does_not_follow_a_task_without_a_journal` | `(fleet, state)` | `@pytest.mark.parametrize('state', ['reopened', 'canceled', 'accepted again'])` | — |
| `test_unfinished_release_holds_for_a_reopened_task_only_under_tasks` | `(fleet, listed)` | `@pytest.mark.parametrize('listed', ['tasks', 'closeout_tasks'])` | — |
| `test_decision_that_does_not_fit_names_the_release_approver` | `(fleet)` | — | — |
| `test_attempt_that_needs_another_decision_names_the_release_approver` | `(fleet, cause)` | `@pytest.mark.parametrize('cause', ['failed', 'unproven'])` | — |
| `interrupt` | `(fleet, host, name, decision, *, before = False)` | — | — |
| `test_decision_that_does_not_belong_to_the_plan_names_the_stage_to_authorize` | `(fleet, packet, action)` | `@pytest.mark.parametrize('packet,action', [({'stage': 'unknown'}, 'authorize_tag'), ({'plan_sha256': '0' * 64}, 'authorize_deployment'), ({'decided_by': ' '}, 'authorize_deployment')])` | — |
| `test_withdrawn_work_before_the_cut_goes_to_the_pm` | `(fleet, change, owner, decided)` | `@pytest.mark.parametrize('decided', [False, True])`, `@pytest.mark.parametrize('change,owner', [(lambda f: f.task_state('active'), 'pm'), (lambda f: f.task_state('active', displayed='canceled'), 'pm'), (lambda f: f.task_state('closed', displayed='superseded', accepted=True), 'pm'), (lambda f: f.world.server.releases[10].update(status='canceled'), 'pm'), (lambda f: f.world.server.tasks[2].update(displayed_state='canceled'), 'pm'), (lambda f: f.world.server.tasks[2].update(status='active', displayed_state='active', is_accepted=False), 'coordinator'), (lambda f: f.world.server.tasks[2].update(status='resolved', displayed_state='resolved'), 'coordinator'), (lambda f: f.world.server.tasks[2].update(accepted_at=None), 'coordinator')], ids=['reopened', 'canceled', 'replaced', 'release-canceled', 'other-task-canceled', 'never-accepted', 'not-closed', 'no-time'])` | — |
| `test_pull_request_that_was_not_observed_on_the_target_holds_the_cut_for_the_pm` | `(fleet, facts)` | `@pytest.mark.parametrize('facts', [{'repo_full_name': 'acme/other'}, {'base_ref': 'maintenance'}, {'status_refresh_error': 'GitHub returned 503'}])` | — |
| `test_files_that_prove_no_acceptance_do_not_make_a_task_reopened` | `(fleet)` | — | — |
| `test_next_step_of_a_finished_release_is_empty` | `(fleet)` | — | — |
| `test_acceptance_recorded_by_an_earlier_cut_makes_an_open_task_reopened` | `(fleet)` | — | — |
| `test_shipped_status_that_a_person_took_back_is_not_overwritten` | `(fleet)` | — | — |
| `test_release_shipped_by_the_github_webhook_holds_until_the_pm_reopens_it` | `(fleet)` | — | — |
| `newer_release_deployed` | `(fleet, host)` | — | — |
| `test_older_release_never_replaces_a_newer_build` | `(fleet)` | — | — |
| `test_older_release_that_had_already_started_never_replaces_a_newer_build` | `(fleet, ended)` | `@pytest.mark.parametrize('ended', ['failed', 'maintenance', 'deploy'])` | — |
| `test_target_commit_that_github_does_not_know_is_uncertain` | `(fleet, answer)` | `@pytest.mark.parametrize('answer', ['unknown', 'timeout'])` | — |
| `test_target_on_another_line_of_development_is_replaced` | `(fleet)` | — | — |
| `test_hook_of_one_release_blocks_every_release_for_the_same_target` | `(fleet)` | — | — |
| `withdraw` | `(host, release)` | — | Move the release journal, and its evidence directory when a hook has run, out of the deliveries directory. |
| `test_release_is_cut_again_after_a_hook_has_run` | `(fleet)` | — | — |
| `test_canceled_release_is_withdrawn_and_the_next_one_delivers_its_task` | `(fleet)` | — | — |
| `test_second_release_with_the_same_commit_goes_on_after_a_new_commit` | `(fleet)` | — | — |
| `test_finished_release_of_another_scope_is_named_and_proves_nothing` | `(fleet, foreign)` | `@pytest.mark.parametrize('foreign', FOREIGN, ids=lambda value: next(iter(value)))` | — |
| `test_delivery_journal_of_another_scope_counts_for_nothing` | `(fleet, foreign)` | `@pytest.mark.parametrize('foreign', FOREIGN, ids=lambda value: next(iter(value)))` | — |
| `correct_hook` | `(host)` | — | Change the approved hook file, as a correction of the hook itself does. |
| `test_unfinished_release_whose_hooks_are_not_ready_stops_the_whole_pass` | `(fleet, change)` | `@pytest.mark.parametrize('change', ['corrected', 'gone', 'variable'])` | — |
| `test_deployed_release_needs_no_hooks_on_the_host` | `(fleet)` | — | — |
| `test_release_whose_hook_needed_a_correction_is_withdrawn_and_cut_again` | `(fleet, ship_at, failed)` | `@pytest.mark.parametrize('ship_at', ['deployment', 'tag'])`, `@pytest.mark.parametrize('failed', ['maintenance', 'acceptance'])` | — |
| `test_copy_of_a_release_journal_of_another_kind_proves_nothing` | `(fleet)` | — | — |
| `test_file_that_is_damaged_during_the_pass_does_not_end_it` | `(fleet)` | — | — |
| `test_host_error_at_a_release_journal_is_a_hold_of_that_release` | `(fleet)` | — | — |
| `test_host_error_while_a_deployed_task_is_read_again_is_a_hold_of_that_task` | `(fleet)` | — | — |
| `test_recorded_decision_survives_a_coordinator_that_dies_before_its_first_read` | `(fleet)` | — | — |
| `test_task_reopened_during_the_cleanup_keeps_its_remaining_resources` | `(fleet)` | — | — |
| `test_two_journals_of_one_release_are_not_guessed_between` | `(fleet)` | — | — |
| `test_task_that_cannot_be_read_again_is_not_shown_as_deployed` | `(fleet, answer, expected)` | `@pytest.mark.parametrize('answer,expected', [(httpx.Response(503, json={}), ('reconcile', 'coordinator')), (httpx.Response(200, json=[]), ('reconcile', 'operator'))])` | — |
| `test_unconfirmed_merge_of_a_deployed_task_stays_the_next_step` | `(fleet)` | — | — |
| `test_release_answer_of_another_shape_goes_to_the_operator` | `(fleet)` | — | — |
| `test_damaged_part_of_a_release_journal_is_named` | `(fleet)` | — | — |
| `test_long_deployment_reports_the_task_as_it_is_afterwards` | `(fleet, status, displayed, accepted)` | `@pytest.mark.parametrize('status,displayed,accepted', [('active', 'active', False), ('closed', 'closed', False), ('closed', 'canceled', True)])` | — |
