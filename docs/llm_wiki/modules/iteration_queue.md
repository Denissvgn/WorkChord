# iteration_queue Module

**Path:** `backend/app/cli/iteration_queue.py`

## Description

Role-local adapters for self-polling runtimes. Only WorkChord connects the queues.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `_AccessPause`, `_AGENT_CONTRACT`, `_CONTEXT_READ`, `_WORK_READ`, `_diagnostic_contact`, `_latest_diagnostic_contact`, `_matches_ids`, `_token_list`, `positive`, `require`, `utcnow` |
| `app.cli.iteration_publish` | `_observed_link_ids` |
| `app.project_access` | `NO_PROJECT_MEMBERSHIP` |
| `contextlib` | `asynccontextmanager` |
| `dataclasses` | `dataclass`, `field` |
| `secrets` | `secrets` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_queue.py"]
    n4["backend/app/project_access.py"]
    n5["backend/tests/test_iteration_coordinator.py"]
    n1 --> n4
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n5 --> n1
    n5 --> n2
    n5 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_queue.md"
    click n4 "../modules/app_project_access.md"
    click n5 "../modules/test_iteration_coordinator.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [app_project_access](../modules/app_project_access.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Runtime](../entities/Runtime.md) | 58 | — | — |
| [Attempt](../entities/iteration_queue_Attempt.md) | 204 | — | — |
| [Review](../entities/Review.md) | 257 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_hold` | `(reason, role, action, contact = None)` | — | — |
| `_context_matches` | `(context, assignment, task)` | — | — |
| `_latest_submission` | `(timeline, task)` | — | Return the submission under review, or None when the task changed in any other way since. |
