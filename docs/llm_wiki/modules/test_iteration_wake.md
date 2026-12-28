# test_iteration_wake Module

**Path:** `backend/tests/test_iteration_wake.py`

## Description

What ends a wait, what a restart keeps, and how refused and unreachable reads are paced and reported.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_profiles`, `iteration_wait_state`, `iteration_watch`, `iteration_profiles` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_profiles` | `ProfileError` |
| `app.cli.iteration_throttle` | `ReadThrottle` |
| `asyncio` | `asyncio` |
| `contextlib` | `suppress` |
| `datetime` | `datetime`, `timezone` |
| `email.message` | `Message` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.wait_world` | `EPOCH`, `Killed`, `World`, `changes`, `gh_refused`, `quota`, `refused`, `task`, `unreachable` |
| `urllib.error` | `HTTPError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_profiles.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_throttle.py"]
    n4["backend/app/cli/iteration_wait_state.py"]
    n5["backend/app/cli/iteration_watch.py"]
    n6["backend/tests/support/wait_world.py"]
    n7["backend/tests/test_iteration_wake.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n3 --> n1
    n4 --> n0
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_throttle.md"
    click n4 "../modules/iteration_wait_state.md"
    click n5 "../modules/iteration_watch.md"
    click n6 "../modules/wait_world.md"
    click n7 "../modules/test_iteration_wake.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Outbound | [iteration_wait_state](../modules/iteration_wait_state.md) |
| Outbound | [iteration_watch](../modules/iteration_watch.md) |
| Outbound | [wait_world](../modules/wait_world.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `owner_notices` | `(result)` | — | — |
| `_post_async` | *(async)* `()` | — | — |
| `test_this_host_notices_a_write_whose_failure_is_swallowed` | `(world, capsys, monkeypatch, write)` | `@pytest.mark.parametrize('write', [lambda: httpx.post('http://127.0.0.1:1/api/x'), lambda: asyncio.run(_post_async()), lambda: iteration_profiles.build_opener(), lambda: subprocess.run(['true'])], ids=['httpx', 'async httpx', 'urllib', 'program'])` | — |
| `gates` | `(*tasks)` | — | — |
| `codes` | `(*names)` | — | — |
| `evidence` | `(review, assignment = None, merge = 'open')` | — | — |
| `claimed` | `(ends)` | — | — |
| `test_a_change_of_the_task_ends_the_wait_and_names_only_what_changed` | `(world, capsys, watch, before, after, expected)` | `@pytest.mark.parametrize('watch', ['task', 'iteration'])`, `@pytest.mark.parametrize(('before', 'after', 'expected'), [row[1:] for row in CHANGES], ids=[row[0] for row in CHANGES])` | — |
| `test_a_claim_that_lapses_ends_the_wait_although_the_task_shows_the_same` | `(world, capsys)` | — | — |
| `test_a_renewed_claim_a_title_and_a_version_are_no_news` | `(world, capsys, after)` | `@pytest.mark.parametrize('after', [{**codes('claim'), **claimed(9000)}, {**codes('claim'), **claimed(5000), 'title': 'Another title', 'version': 8}, {**codes('claim'), **claimed(5000), 'updated_at': '2026-12-27T00:00:00Z', 'version': 9}], ids=['renewed', 'title', 'version'])` | — |
| `test_a_pull_request_reports_each_outcome_once` | `(world, capsys)` | — | — |
| `test_a_file_or_process_of_the_host_ends_the_wait_within_a_second` | `(world, capsys, kind)` | `@pytest.mark.parametrize('kind', ['file', 'process'])` | — |
| `test_a_change_that_nobody_notifies_is_reported_within_two_minutes` | `(world, capsys, second)` | `@pytest.mark.parametrize('second', [1, 29, 31, 100, 200, 363, 365, 700, 1499, 1501])` | — |
| `test_a_change_survives_the_end_of_the_process` | `(world, capsys, monkeypatch, fault)` | `@pytest.mark.parametrize('fault', ['before the print', 'after the print', 'between two calls'])` | — |
| `_child` | `(tmp_path, *argv, timeout)` | — | The command as its own process, on its real clock. Only a process of this test is watched. |
| `_run_child` | `(command)` | — | — |
| `test_a_killed_process_leaves_its_change_for_the_next_one` | `(tmp_path)` | — | — |
| `test_one_process_waits_on_a_state_file_until_it_ends` | `(tmp_path)` | — | — |
| `test_a_second_wait_sends_no_request` | `(world, capsys)` | — | — |
| `test_a_watch_keeps_its_baseline_when_others_come_and_go` | `(world, capsys)` | — | — |
| `test_another_instance_or_repository_is_never_compared` | `(world, capsys, other)` | `@pytest.mark.parametrize('other', ['instance', 'repository'])` | — |
| `version_one` | `(**changes)` | — | A state as the previous version of the command wrote it: six task fields, and counts for each refused service. |
| `test_an_older_file_keeps_its_values_and_its_missing_fields_are_no_change` | `(world, capsys)` | — | — |
| `test_an_older_file_keeps_its_cooldown_its_counts_and_its_stopped_watch` | `(world, capsys)` | — | — |
| `test_a_newer_or_foreign_file_is_refused_and_left_alone` | `(world, capsys, content, reason)` | `@pytest.mark.parametrize(('content', 'reason'), [({'version': 3, 'identity': {}, 'sample': {}, 'watches': {}}, 'newer version'), ({'version': '2', 'identity': {}, 'sample': {}}, 'not a wait baseline'), ({'version': 2, 'identity': {}, 'sample': {}, 'watches': []}, 'not a wait baseline'), ({'version': 3}, 'not a wait baseline'), ({'notes': 'of somebody'}, 'not a wait baseline')])` | — |
| `test_a_refused_watch_is_read_four_times_and_holds_back_no_other` | `(world, capsys, service)` | `@pytest.mark.parametrize('service', ['github', 'workchord'])` | — |
| `test_a_neighbour_gives_no_read_back_and_loses_none` | `(world, capsys, neighbour)` | `@pytest.mark.parametrize('neighbour', ['healthy', 'refused every other time'])` | — |
| `test_only_refusals_stop_a_watch_and_one_count_serves_both` | `(world, capsys)` | — | — |
| `test_a_named_cooldown_holds_across_calls_and_sets` | `(world, capsys, case)` | `@pytest.mark.parametrize('case', ['killed', 'added', 'left'])` | — |
| `test_new_watches_in_a_running_cooldown_wait_for_its_end` | `(world, capsys, refused_first, later, case)` | `@pytest.mark.parametrize(('refused_first', 'later', 'case'), [(['--pr', 7], ['--pr', 8], 'named time'), (['--task', 5], ['--task', 6], 'named time'), (['--task', 5], ['--task', 6], '503 after a good read'), (['--pr', 7, '--pr', 8], ['--pr', 7, '--pr', 8], 'all left and came back'), (['--pr', 7], ['--pr', 7], 'other repository'), (['--pr', 7], ['--pr', 7], 'stopped and retried')], ids=['pull request', 'task', '503', 'all left', 'repository', 'retried'])` | No watch of the later calls has a value or a counted failure. The cooldown comes from an earlier call. |
| `test_a_call_that_ends_when_the_cooldown_does_reads_new_watches_then` | `(world, capsys)` | — | — |
| `test_new_watches_that_cannot_be_read_hold_without_a_cooldown_of_their_service` | `(world, capsys, cooldown)` | `@pytest.mark.parametrize('cooldown', ['none', 'over', 'of the other service'])` | — |
| `test_a_wait_on_another_instance_forgets_the_cooldown_of_the_one_before` | `(world, capsys)` | — | A file is for one instance. The cooldown of GitHub belongs to this host and stays. |
| `test_a_retry_is_kept_when_its_first_read_does_not_reach_the_service` | `(world, capsys)` | — | — |
| `test_a_retry_that_gives_nothing_back_leaves_no_file` | `(world, capsys)` | — | — |
| `test_the_owner_gives_one_watch_its_reads_back` | `(world, capsys)` | — | — |
| `test_a_paused_or_stopped_wait_lasts_until_its_timeout` | `(world, capsys)` | — | — |
| `test_an_unreachable_host_is_named_once_and_read_on` | `(world, capsys)` | — | — |
| `test_a_service_that_names_a_time_is_unreachable_and_not_refused` | `(world, capsys)` | — | — |
| `test_a_long_named_time_is_waited_out_by_the_whole_service` | `(world, capsys)` | — | — |
| `test_a_cooldown_that_ends_during_a_slow_read_is_followed_at_once` | `(world, capsys)` | — | — |
| `test_a_clock_that_runs_on_while_the_sleep_is_worked_out_gives_no_negative_sleep` | `(world, capsys)` | — | — |
| `test_a_file_that_cannot_be_looked_at_is_unavailable_and_no_change` | `(world, capsys, monkeypatch)` | — | — |
| `test_the_status_says_whether_a_service_refused_the_rate` | `(monkeypatch, status, retry_after, is_refused)` | `@pytest.mark.parametrize(('status', 'retry_after', 'is_refused'), [(429, None, True), (429, '60', True), (503, '1', False)])` | — |
| `test_the_file_holds_what_a_restart_needs` | `(world, capsys)` | — | — |
| `test_a_first_read_that_fails_holds_and_one_that_is_refused_is_counted` | `(world, capsys)` | — | — |
| `test_everything_together` | `(world, capsys)` | — | — |
| `test_a_quota_is_read_for_the_named_binding_only` | `(world, capsys, item)` | `@pytest.mark.parametrize('item', ['57', '57:model-b'])` | — |
| `test_a_quota_reports_a_moved_actor_and_no_figure` | `(world, capsys, after, changed)` | `@pytest.mark.parametrize(('after', 'changed'), [(quota(57, available_units='11.5'), None), (quota(57, account_id=9), {'account_id': 9}), (quota(57, catalog_key='model-b'), {'model': 'model-b'}), (quota(57, 'unavailable', 'supplier_account_unlinked', 'link_account', account_id=None, account_kind=None), {'account_id': None, 'account_kind': None, 'state': 'unavailable', 'reason': 'supplier_account_unlinked', 'next_action': 'link_account'})], ids=['figure', 'account', 'model', 'unlinked'])` | — |
| `test_a_quota_that_cannot_be_read_is_unavailable_and_no_change` | `(world, capsys, answer)` | `@pytest.mark.parametrize('answer', ['forbidden', 'other actor', 'other model', 'older server'])` | — |
| `test_a_provider_without_notifications_is_seen_by_the_timer` | `(world, capsys)` | — | — |
| `test_a_quota_needs_an_actor` | `(world, capsys, item)` | `@pytest.mark.parametrize('item', ['0', 'x', '57:', '-3'])` | — |
| `test_one_day_with_refusals_beside_a_read_every_thirty_minutes` | `(world, capsys, record_property)` | — | — |
