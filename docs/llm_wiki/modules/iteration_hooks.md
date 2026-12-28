# iteration_hooks Module

**Path:** `backend/app/cli/iteration_hooks.py`

## Description

Run repeatable repository hooks on a credential-free POSIX qualification host.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `load_json`, `verify_qualification`, `write_json_atomic` |
| `app.cli.iteration_hook_process` | `remove_container` |
| `app.cli.iteration_profiles` | `_path`, `load_profiles` |
| `concurrent.futures` | `ThreadPoolExecutor` |
| `contextlib` | `ExitStack`, `contextmanager` |
| `dataclasses` | `dataclass`, `field` |
| `fcntl` | `fcntl`, `fcntl` |
| `graphlib` | `TopologicalSorter` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `platform` | `platform` |
| `re` | `re` |
| `shutil` | `shutil` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `threading` | `threading` |
| `time` | `time` |
| `tomllib` | `tomllib` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_advisory.py"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["backend/app/cli/iteration_hook_process.py"]
    n3["backend/app/cli/iteration_hooks.py"]
    n4["backend/app/cli/iteration_profiles.py"]
    n5["backend/app/cli/iteration_publish.py"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n4
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/iteration_hook_process.md"
    click n3 "../modules/iteration_hooks.md"
    click n4 "../modules/iteration_profiles.md"
    click n5 "../modules/iteration_publish.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_advisory](../modules/iteration_advisory.md) |
| Inbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_hook_process](../modules/iteration_hook_process.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [HookRun](../entities/HookRun.md) | 31 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_name` | `(value)` | — | — |
| `_relative` | `(value)` | — | — |
| `_strings` | `(value)` | — | — |
| `_bounded` | `(value, key, maximum = None)` | — | — |
| `_sha` | `(path)` | — | — |
| `_git` | `(cwd, env, *args)` | — | — |
| `_environment` | `(home)` | — | — |
| `_inside` | `(root, value)` | — | — |
| `hook_dependencies` | `(name, spec)` | — | — |
| `_target` | `(context)` | — | — |
| `_acquire` | `(stack, path)` | — | — |
| `_capacity` | `(state, limit)` | `@contextmanager` | Change the shared host budget only after every user of the old budget exits. |
| `_checkout` | `(path, context)` | — | — |
| `_runtime` | `(spec, context)` | — | — |
| `_inputs` | `(root, paths)` | — | — |
| `_verified` | `(path, key = None, *, lane = None)` | — | — |
| `_command` | `(spec, runtime, checkout, attempt, cwd)` | — | — |
| `_execute` | `(context, name, spec, pending, fds, scratch, dependencies, lane, slot)` | — | — |
| `_recover_container` | `(marker, env)` | — | — |
| `_recover` | `(pending, context)` | — | — |
| `_run_one` | `(context, name, spec, dependencies)` | — | — |
| `add_hook_arguments` | `(commands)` | — | — |
| `run_hooks` | `(args)` | — | — |
