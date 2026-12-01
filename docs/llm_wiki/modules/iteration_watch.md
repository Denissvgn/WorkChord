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
    n3["backend/app/cli/iteration_watch.py"]
    n4["backend/tests/test_iteration_watch.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_watch.md"
    click n4 "../modules/test_iteration_watch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `add_arguments` | `(commands) -> None` | — | — |
| `_add_reader_arguments` | `(command, *, required: bool) -> None` | — | — |
| `_reader` | `(args, http_get)` | — | Return a GET bound to the profile origin and credential, the origin, and the credential variable names. |
| `_pick` | `(value: Any, field: str) -> Any` | — | — |
| `_text` | `(value: Any) -> str` | — | — |
| `_emit` | `(value: Any) -> None` | — | — |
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
| `wait` | `(args, *, http_get = _get_json, run = subprocess.run, clock = time.monotonic, sleep = time.sleep, pid_alive = _pid_alive) -> int` | — | — |
