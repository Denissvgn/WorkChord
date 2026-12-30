# iteration_delivery Module

**Path:** `backend/app/cli/iteration_delivery.py`

## Description

Resume deliveries from publication to a verified deployment, on whichever host is configured.

One pass finds every delivery and release journal of the project under the
host's state root, takes the coordinator steps that recorded decisions already
authorize, and names who owns each remaining step. It adds no authority and no
second deployment path: the supervisor and the release runner do the work.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish`, `iteration_recovery`, `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `load_json`, `naming_files_beside` |
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `Scope`, `_read_pm_capabilities`, `_validate_pm_capabilities`, `activate`, `utcnow` |
| `app.cli.iteration_profiles` | `ProfileError`, `_check`, `_path`, `_service_origin`, `load_profiles` |
| `app.cli.iteration_supervisor` | `READBACK_ERRORS`, `acceptance_receipt`, `coordinate_delivery` |
| `asyncio` | `asyncio` |
| `contextlib` | `ExitStack` |
| `dataclasses` | `replace` |
| `httpx` | `httpx` |
| `importlib.metadata` | `PackageNotFoundError`, `version` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n2["backend/app/cli/iteration_delivery.py"]
    n3["backend/app/cli/iteration_profiles.py"]
    n4["backend/app/cli/iteration_publish.py"]
    n5["backend/app/cli/iteration_recovery.py"]
    n6["backend/app/cli/iteration_release.py"]
    n7["backend/app/cli/iteration_supervisor.py"]
    n8["backend/tests/support/live_saved_work.py"]
    n9["backend/tests/support/saved_work.py"]
    n10["backend/tests/test_iteration_delivery.py"]
    n11["backend/tests/test_iteration_review.py"]
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n1
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n4
    n7 --> n0
    n7 --> n4
    n7 --> n5
    n8 --> n0
    n8 --> n2
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n8 --> n9
    n9 --> n0
    n9 --> n2
    n9 --> n10
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n4
    n10 --> n6
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n4
    n11 --> n6
    n11 --> n7
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_profiles.md"
    click n4 "../modules/iteration_publish.md"
    click n5 "../modules/iteration_recovery.md"
    click n6 "../modules/iteration_release.md"
    click n7 "../modules/iteration_supervisor.md"
    click n8 "../modules/live_saved_work.md"
    click n9 "../modules/saved_work.md"
    click n10 "../modules/test_iteration_delivery.md"
    click n11 "../modules/test_iteration_review.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [live_saved_work](../modules/live_saved_work.md) |
| Inbound | [saved_work](../modules/saved_work.md) |
| Inbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Inbound | [test_iteration_review](../modules/test_iteration_review.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_recovery](../modules/iteration_recovery.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [iteration_supervisor](../modules/iteration_supervisor.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Blocked](../entities/Blocked.md) | 45 | `Hold` | A prerequisite is missing; the checks name each one and who can supply it. |
| [Setup](../entities/Setup.md) | 63 | — | One host's view of the delivery, read from operator-owned profiles and the environment. |
| [History](../entities/History.md) | 506 | — | What the journals of this host prove about deployed work; derived on every pass and never stored. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `runner_version` | `() -> str \| None` | — | — |
| `_check_server` | *(async)* `(setup)` | — | Read the live contract, both identities and the current writer without changing anything. |
| `_activate` | *(async)* `(setup)` | — | — |
| `_confirmation` | `(setup, writer)` | — | Read from WorkChord that this process is still the PM's only writer. |
| `_worker_run` | `(record, workchord)` | — | — |
| `_task_route` | `(setup, record, run, coordinator, workchord)` | — | Let the task's state on the server decide before this journal does. |
| `_worker_route` | `(setup, record, run)` | — | Say how the worker's unfinished step can continue without the session that started it. |
| `_delivery` | `(setup, path, host, clients)` | — | — |
| `_held` | `(setup, exc)` | — | The owner and action for what stopped this step now, whatever an earlier pass recorded. |
| `_unexpected` | `(path, exc)` | — | — |
| `_run_release` | `(setup, path, plan, decisions, host, clients)` | — | — |
| `_settle` | `(setup, entry, history, workchord)` | — | Show an accepted task as deployed only while the journals and the task itself, read again now, prove it. |
| `_speaks_for` | `(row, entry, waiting)` | — | Whether a row under `retained` says the next step of this delivery too. |
| `_recover` | `(setup, writer, clients, deliveries)` | — | What waits in the recovery list and what became of a used decision, one row for each task. |
| `_pass` | `(setup, host, clients)` | — | — |
| `_emit` | `(setup, result)` | — | — |
| `deliver` | `(args, *, provider = None)` | — | — |
| `_check_operator` | `(setup)` | — | — |
| `add_arguments` | `(commands)` | — | — |
