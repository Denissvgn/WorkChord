# test_iteration_watch Module

**Path:** `backend/tests/test_iteration_watch.py`

## Description

Compact WorkChord reads and blocking waits through scripted server, provider and host state.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_watch` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_profiles` | `ProfileError` |
| `app.cli.iteration_throttle` | `ReadThrottle`, `ReadThrottle`, `ReadThrottle` |
| `json` | `json` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_profiles.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_throttle.py"]
    n4["backend/app/cli/iteration_watch.py"]
    n5["backend/tests/test_iteration_watch.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_throttle.md"
    click n4 "../modules/iteration_watch.md"
    click n5 "../modules/test_iteration_watch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Outbound | [iteration_watch](../modules/iteration_watch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Clock](../entities/Clock.md) | 34 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `profile` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `_task` | `(task_id, status = 'active', **changes)` | — | — |
| `_serve` | `(*samples)` | — | Return each scripted response in turn, then repeat the last one. |
| `_run` | `(command, argv, capsys, **injected)` | — | — |
| `_wait` | `(argv, capsys, clock = None, **injected)` | — | — |
| `test_api_prints_only_matching_rows_and_requested_fields` | `(profile, capsys)` | — | — |
| `test_api_reads_one_object_and_a_paged_list` | `(profile, capsys)` | — | — |
| `test_the_dispatch_reader_is_sent_as_an_operator_credential_and_other_references_as_agent` | `(profile, capsys, monkeypatch)` | — | — |
| `test_wait_sees_a_change_in_a_nested_task` | `(profile, tmp_path, capsys)` | — | — |
| `test_a_baseline_from_another_instance_or_repository_is_not_compared` | `(profile, tmp_path, capsys)` | — | — |
| `test_api_refuses_a_path_outside_the_api` | `(profile, path)` | `@pytest.mark.parametrize('path', ['tasks/1', '/tasks/../admin', '//example.invalid/x', '/tasks/1 extra'])` | — |
| `test_missing_credential_holds_through_the_command_entry_point` | `(profile, monkeypatch, capsys)` | — | — |
| `test_wait_ends_on_a_task_change_and_reports_only_changed_fields` | `(profile, tmp_path, capsys)` | — | — |
| `test_wait_reports_no_change_at_the_timeout` | `(profile, tmp_path, capsys)` | — | — |
| `test_a_change_between_two_waits_is_reported_by_the_next_wait` | `(profile, tmp_path, capsys)` | — | — |
| `test_an_unreadable_watch_is_not_a_change` | `(profile, tmp_path, capsys)` | — | — |
| `_pull_requests` | `(*rollups)` | — | — |
| `_check` | `(status, conclusion = None)` | — | — |
| `test_wait_ignores_each_finished_check_until_the_pull_request_has_an_outcome` | `(profile, tmp_path, capsys)` | — | — |
| `test_wait_ends_when_a_process_exits_or_a_result_file_appears` | `(tmp_path, capsys)` | — | — |
| `test_wait_never_overwrites_a_file_that_is_not_its_baseline` | `(tmp_path, content)` | `@pytest.mark.parametrize('content', ['{"unrelated": true}', '{}', '{"identity": [], "sample": {}}', 'not json'])` | — |
| `test_wait_refuses_an_incomplete_request` | `(tmp_path, argv)` | `@pytest.mark.parametrize('argv', [[], ['--task', '1'], ['--pr', '7'], ['--pid', '1', '--timeout', '0']])` | — |
| `test_throttle_persists_only_for_the_affected_service` | `(profile, tmp_path, capsys)` | — | — |
| `test_github_rate_limit_survives_restart_and_caps_failed_probes` | `(tmp_path, capsys)` | — | — |
| `test_healthy_sibling_does_not_reset_retry_budget` | `(profile, tmp_path, capsys)` | — | — |
| `test_alternating_failures_leave_the_previous_watch_budget_intact` | `(profile, tmp_path, capsys)` | — | — |
