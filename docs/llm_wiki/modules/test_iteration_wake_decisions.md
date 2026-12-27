# test_iteration_wake_decisions Module

**Path:** `backend/tests/test_iteration_wake_decisions.py`

## Description

A wake-up is a reason to read again. What the coordinator then does follows from WorkChord alone.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `activate`, `host`, `tick` |
| `app.services.pm_harness_service` | `INSTALLATION_PREFIX` |
| `dataclasses` | `replace` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.support.wait_world` | `World`, `changes`, `quota` |
| `tests.test_iteration_coordinator` | `coordinator_args`, `workspace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_coordinator.py"]
    n1["backend/app/services/pm_harness_service.py"]
    n2["backend/tests/support/wait_world.py"]
    n3["backend/tests/test_iteration_coordinator.py"]
    n4["backend/tests/test_iteration_wake_decisions.py"]
    n0 --> n1
    n3 --> n0
    n3 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/pm_harness_service.md"
    click n2 "../modules/wait_world.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_iteration_wake_decisions.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [pm_harness_service](../modules/pm_harness_service.md) |
| Outbound | [wait_world](../modules/wait_world.md) |
| Outbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | A wait on the same task, iteration and quota that the coordinator reads. |
| `poll` | *(async)* `(writer)` | — | One poll of the running coordinator: its result, or why it holds and for whom. |
| `client` | `(world)` | — | — |
| `change_nothing` | `(world)` | — | — |
| `add_approval_gate` | `(world)` | — | — |
| `move_version` | `(world)` | — | — |
| `keep_attempt_running` | `(world)` | — | — |
| `disable_reviewer` | `(world)` | — | — |
| `test_what_changed_after_the_wake_up_decides` | *(async)* `(world, tmp_path, monkeypatch, capsys, woken, change, expected)` | `@pytest.mark.parametrize('woken', [True, False], ids=['after a wake-up', 'without one'])`, `@pytest.mark.parametrize(('change', 'expected'), [(change_nothing, ('assigned', None)), (add_approval_gate, ('await_owner_approval', 'owner')), (move_version, ('refresh_task', 'pm')), (keep_attempt_running, ('finish_current_work', 'worker')), (disable_reviewer, ('check_role_access', 'verifier'))], ids=['nothing', 'approval gate', 'version', 'lapsed claim', 'reviewer'])` | — |
| `test_one_change_that_wakes_two_coordinators_makes_one_assignment` | *(async)* `(world, capsys)` | — | — |
| `test_a_repeated_notification_wakes_at_most_once_for_each_call_and_assigns_nothing` | *(async)* `(world, capsys)` | — | — |
| `reject_the_review` | `(world)` | — | The task is back with its worker, as WorkChord shows it after a rejection. |
| `test_a_late_or_reordered_notification_decides_nothing` | *(async)* `(world, capsys, change, expected)` | `@pytest.mark.parametrize(('change', 'expected'), [(reject_the_review, 'waiting'), (add_approval_gate, ('await_owner_approval', 'owner'))], ids=['rejected', 'gate'])` | One file tells late of a passed review, then another one of the older submission. WorkChord shows what counts. |
| `test_a_capture_that_shows_free_quota_does_not_free_a_used_up_one` | *(async)* `(world, capsys)` | — | — |
