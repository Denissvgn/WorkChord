# test_iteration_delivery_argv Module

**Path:** `backend/tests/test_iteration_delivery_argv.py`

## Description

Keep releases with argv hooks out of a supervised pass, and show that their own command can finish them afterwards.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `load_json` |
| `argparse` | `Namespace` |
| `hashlib` | `sha256` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sys` | `sys` |
| `tests.test_iteration_delivery` | `fleet` |
| `tests.test_iteration_release` | `ADMIN`, `git` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_release.py"]
    n2["backend/tests/test_iteration_delivery.py"]
    n3["backend/tests/test_iteration_delivery_argv.py"]
    n4["backend/tests/test_iteration_release.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n1
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/test_iteration_delivery.md"
    click n3 "../modules/test_iteration_delivery_argv.md"
    click n4 "../modules/test_iteration_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ArgvRelease](../entities/ArgvRelease.md) | 20 | — | A release that `workchord-iteration release` runs, with its journal in the directory of a supervised host. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_argv_release_is_refused_untouched_and_finished_by_its_own_command` | `(fleet, state, environment, cleanup, relative)` | `@pytest.mark.parametrize('relative', [False, True])`, `@pytest.mark.parametrize('state,environment,cleanup', [('planned', 'shared', False), ('tagged', 'shared', False), ('tagged', None, False), ('deployed', 'shared', False), ('recorded', 'shared', False), ('recorded', None, False), ('shipped', 'shared', True), ('finished', 'shared', False), ('finished', None, False)])` | — |
| `test_argv_plan_is_refused_before_any_write` | `(fleet)` | — | — |
| `test_tasks_of_a_finished_argv_release_leave_with_its_journal` | `(fleet)` | — | — |
