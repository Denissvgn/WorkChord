# Runtime

**Location:** `backend/app/cli/iteration_queue.py:58`
**Kind:** Class
**Bases:** —
**Module:** [iteration_queue](../modules/iteration_queue.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Runtime` in `backend/app/cli/iteration_queue.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `connection` | `Connection` | *required* | — |
| `actor` | `int` | *required* | — |
| `project` | `int` | *required* | — |
| `iteration` | `int` | *required* | — |
| `model` | `str` | *required* | — |
| `kind` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `identify` | *(async)* `(role, scope, *alternative_scopes, features = (), operation = 'queue access', prior_contact = None)` | — | Authorize from a fresh advertisement and use prior contact only for diagnostics. |
| `_authorize` | *(async)* `(role, *scopes, features, operation, prior_contact = None)` | `@asynccontextmanager` | — |
| `check` | `(item, purpose)` | — | — |
| `begin` | *(async)* `()` | — | — |
| `review` | *(async)* `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Runtime (backend/app/cli/iteration_queue.py)"]
    n1["test_handoff_dispatch_with_real_readiness_and_revoked_grant (backend/tests/test_iteration_coordinator.py)"]
    n2["test_role_queue_reports_only_known_blockers (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_queue.md"
    click n1 "../modules/test_iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_queue](../modules/iteration_queue.md) | 5 | `actor`, `connection`, `iteration`, `kind`, `model`, `project` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_handoff_dispatch_with_real_readiness_and_revoked_grant` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_role_queue_reports_only_known_blockers` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
