# _RoleContact

**Location:** `backend/app/cli/iteration_coordinator.py:230`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The current diagnostic timestamp for a matched actor.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `actor_id` | `int` | *required* | — |
| `seen` | `str \| None` | *required* | — |
| `profile_id` | `int \| None` | `None` | — |
| `team_keys` | `tuple[str \| None, str \| None] \| None` | `field(default=None, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__bool__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_RoleContact (backend/app/cli/iteration_coordinator.py)"]
    n1["_candidate (backend/app/cli/iteration_coordinator.py)"]
    n2["_check_team (backend/app/cli/iteration_coordinator.py)"]
    n3["_PollEvidence.finalize_queue_holds (backend/app/cli/iteration_coordinator.py)"]
    n4["_PollEvidence.observe_role (backend/app/cli/iteration_coordinator.py)"]
    n5["_PollEvidence.profile_contact (backend/app/cli/iteration_coordinator.py)"]
    n6["_team_pm_contact (backend/app/cli/iteration_coordinator.py)"]
    n7["member (backend/app/cli/iteration_coordinator.py)"]
    n8["NewAttempt._quota (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
    click n4 "../modules/iteration_coordinator.md"
    click n5 "../modules/iteration_coordinator.md"
    click n6 "../modules/iteration_coordinator.md"
    click n7 "../modules/iteration_coordinator.md"
    click n8 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | `actor_id`, `profile_id`, `seen`, `team_keys` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_candidate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_check_team` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_PollEvidence.finalize_queue_holds` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_PollEvidence.observe_role` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_PollEvidence.profile_contact` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_team_pm_contact` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `member` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `NewAttempt._quota` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
