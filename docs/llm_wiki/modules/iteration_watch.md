# iteration_watch Module

**Path:** `backend/app/cli/iteration_watch.py`

## Description

Read WorkChord state and wait for it to change.

``api`` makes one bounded GET with a profile credential and prints a compact
selection. ``wait`` blocks until a watched task, iteration, pull request,
supplier quota, process or file changes, then prints only what changed. It
also ends for a watch that needs its owner. Neither command changes WorkChord,
Git or GitHub, and what ``wait`` prints is a reason to read again, never a
decision.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_profiles` | `ProfileError`, `_get_json`, `_read` |
| `app.cli.iteration_publish` | `_journal_lock` |
| `app.cli.iteration_throttle` | `github_throttle` |
| `app.cli.iteration_wait_state` | `WaitState`, `service_of` |
| `app.cli.reviewer_preflight` | `IDENTITIES`, `FEATURE`, `IDENTITIES`, `check_reviewer` |
| `contextlib` | `ExitStack` |
| `datetime` | `datetime` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `time` | `time` |
| `typing` | `Any` |
| `urllib.parse` | `urlencode` |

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
    n6["backend/app/cli/reviewer_preflight.py"]
    n7["backend/tests/support/wait_world.py"]
    n8["backend/tests/test_iteration_wake.py"]
    n9["backend/tests/test_iteration_watch.py"]
    n10["backend/tests/test_reviewer_preflight_runner.py"]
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
    n5 --> n6
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n5
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n5
    n10 --> n2
    n10 --> n5
    n10 --> n6
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_throttle.md"
    click n4 "../modules/iteration_wait_state.md"
    click n5 "../modules/iteration_watch.md"
    click n6 "../modules/reviewer_preflight.md"
    click n7 "../modules/wait_world.md"
    click n8 "../modules/test_iteration_wake.md"
    click n9 "../modules/test_iteration_watch.md"
    click n10 "../modules/test_reviewer_preflight_runner.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [wait_world](../modules/wait_world.md) |
| Inbound | [test_iteration_wake](../modules/test_iteration_wake.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Inbound | [test_reviewer_preflight_runner](../modules/test_reviewer_preflight_runner.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Outbound | [iteration_wait_state](../modules/iteration_wait_state.md) |
| Outbound | [reviewer_preflight](../modules/reviewer_preflight.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_WaitLoop](../entities/WaitLoop.md) | 355 | — | One call: read what is due, end for news or at the timeout, otherwise sleep until something is due. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `add_arguments` | `(commands) -> None` | — | — |
| `_add_reader_arguments` | `(command, *, required: bool) -> None` | — | — |
| `_reader` | `(args, http_get)` | — | Return a GET bound to the profile origin and credential, the origin, and the credential variable names. |
| `_pick` | `(value: Any, field: str) -> Any` | — | — |
| `_text` | `(value: Any) -> str` | — | — |
| `_emit` | `(value: Any) -> None` | — | — |
| `reviewer_check` | `(args, *, http_get = _get_json)` | — | Use only the configured project PM reader, never the dispatch administrator. |
| `api` | `(args, *, http_get = _get_json) -> int` | — | — |
| `_task` | `(row: dict, now: float) -> dict` | — | — |
| `_task_tree` | `(rows: list, now: float) -> dict` | — | Flatten an iteration's root tasks and every nested child into one map by task ID. |
| `_quota` | `(data: dict, actor: int, model: str \| None) -> dict` | — | What WorkChord has recorded for one actor and model, without amounts. WorkChord judges it, not this host. |
| `_checks` | `(rollup: Any) -> str` | — | Reduce a check rollup to one state so a wait ends on an outcome, not on each finished job. |
| `_pull_request` | `(number: int, repository: str, run, env: dict) -> dict` | — | — |
| `_pid_alive` | `(pid: int) -> bool` | — | — |
| `_file` | `(path: Path) -> dict \| None` | — | — |
| `_quota_watch` | `(item: str, read)` | — | — |
| `_watches` | `(args, read, run, env, pid_alive, wall) -> dict` | — | Map each watch name to a function returning its current comparable value. |
| `_delta` | `(before: Any, after: Any) -> tuple[Any, Any]` | — | — |
| `_add_new_fields` | `(sample: dict, current: dict) -> None` | — | Take over the task fields that a baseline of an older version lacks. That is no change of the task. |
| `_events` | `(before: dict, after: dict) -> list[dict]` | — | — |
| `_check_request` | `(args) -> None` | — | — |
| `_only_wait` | `(path: Path)` | — | The lock of a state file. It ends with the process that holds it. |
| `wait` | `(args, *, http_get = _get_json, run = subprocess.run, clock = time.monotonic, sleep = time.sleep, pid_alive = _pid_alive, wall = time.time) -> int` | — | — |
