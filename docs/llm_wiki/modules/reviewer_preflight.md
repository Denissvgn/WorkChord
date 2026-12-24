# reviewer_preflight Module

**Path:** `backend/app/cli/reviewer_preflight.py`

## Description

Compare two PM-only reads of one proposed handoff. No dispatch or approval tokens.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `urllib.parse` | `urlencode` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_coordinator.py"]
    n1["backend/app/cli/iteration_watch.py"]
    n2["backend/app/cli/reviewer_preflight.py"]
    n3["backend/tests/test_iteration_coordinator.py"]
    n4["backend/tests/test_reviewer_feasibility.py"]
    n5["backend/tests/test_reviewer_preflight_runner.py"]
    n0 --> n2
    n1 --> n2
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n4 --> n2
    n5 --> n1
    n5 --> n2
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_watch.md"
    click n2 "../modules/reviewer_preflight.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_reviewer_feasibility.md"
    click n5 "../modules/test_reviewer_preflight_runner.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Inbound | [iteration_watch](../modules/iteration_watch.md) |
| Inbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |
| Inbound | [test_reviewer_feasibility](../modules/test_reviewer_feasibility.md) |
| Inbound | [test_reviewer_preflight_runner](../modules/test_reviewer_preflight_runner.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_hold` | `(reason)` | — | — |
| `check_reviewer` | `(read, task_id, *, expected_task_version, executor_actor_id, executor_binding_id, reviewer_profile_id, reviewer_binding_id, assessment_id = None, confirm = None)` | — | Call before selection, then again with the original fingerprint immediately before the write. |
