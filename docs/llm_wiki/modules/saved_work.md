# saved_work Module

**Path:** `backend/tests/support/saved_work.py`

## Description

A stand-in WorkChord with tasks that wait in the recovery list, a real repository, and a scripted GitHub.

It follows the server where a command depends on it: a requeue is accepted only for the state it names and raises the
task version, an assessment belongs to one version, and a repeated key gets the recorded answer.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_delivery` | `deliver` |
| `app.utils.time` | `utc_now` |
| `copy` | `deepcopy` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `tests.test_iteration_coordinator` | `workspace` |
| `tests.test_iteration_delivery` | `INSTALLATIONS` |
| `tests.test_iteration_release` | `ADMIN`, `REPO`, `commit`, `git` |
| `tests.test_iteration_release_target` | `SECRET` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/saved_work.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/saved_work.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (7) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SavedWorld](../entities/SavedWorld.md) | 52 | — | The fleet of the delivery tests with a server that also answers the PM's reads and recovery writes. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `unwritten` | `(asked)` | — | The agent requests of a pass that are neither a read nor one of its known writes. |
| `repository_state` | `(root)` | — | Each reference, worktree and uncommitted change of a repository. |
| `refusal` | `(status, code)` | — | — |
| `said` | `(row)` | — | Who has to do what, in one tuple. |
