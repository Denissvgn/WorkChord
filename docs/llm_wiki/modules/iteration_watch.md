# iteration_watch Module

**Path:** `backend/app/cli/iteration_watch.py`

## Description

Read WorkChord state and wait for it to change.

``api`` makes one bounded GET with a profile credential and prints a compact
selection. ``wait`` blocks until a watched task, iteration, pull request,
process or file changes, then prints only what changed. Neither command
changes WorkChord, Git or GitHub.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `load_json`, `write_json_atomic` |
| `app.cli.iteration_profiles` | `ProfileError`, `_get_json`, `_read` |
| `app.cli.iteration_throttle` | `ReadThrottle`, `cooldown`, `github_throttle` |
| `app.cli.reviewer_preflight` | `IDENTITIES`, `FEATURE`, `IDENTITIES`, `check_reviewer` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `time` | `time` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_profiles.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_throttle.py"]
    n4["backend/app/cli/iteration_watch.py"]
    n5["backend/app/cli/reviewer_preflight.py"]
    n6["backend/tests/test_iteration_watch.py"]
    n7["backend/tests/test_reviewer_preflight_runner.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n5
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n7 --> n2
    n7 --> n4
    n7 --> n5
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_throttle.md"
    click n4 "../modules/iteration_watch.md"
    click n5 "../modules/reviewer_preflight.md"
    click n6 "../modules/test_iteration_watch.md"
    click n7 "../modules/test_reviewer_preflight_runner.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Inbound | [test_reviewer_preflight_runner](../modules/test_reviewer_preflight_runner.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Outbound | [reviewer_preflight](../modules/reviewer_preflight.md) |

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
| `_task` | `(row: dict) -> dict` | — | — |
| `_task_tree` | `(rows: list) -> dict` | — | Flatten an iteration's root tasks and every nested child into one map by task ID. |
| `_checks` | `(rollup: Any) -> str` | — | Reduce a check rollup to one state so a wait ends on an outcome, not on each finished job. |
| `_pull_request` | `(number: int, repository: str, run, env: dict) -> dict` | — | — |
| `_pid_alive` | `(pid: int) -> bool` | — | — |
| `_file` | `(path: Path) -> dict \| None` | — | — |
| `_watches` | `(args, read, run, env, pid_alive) -> dict` | — | Map each watch name to a function returning its current comparable value. |
| `_delta` | `(before: Any, after: Any) -> tuple[Any, Any]` | — | — |
| `_events` | `(before: dict, after: dict) -> list[dict]` | — | — |
| `wait` | `(args, *, http_get = _get_json, run = subprocess.run, clock = time.monotonic, sleep = time.sleep, pid_alive = _pid_alive, wall = time.time) -> int` | — | — |
