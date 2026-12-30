# _PollEvidence

**Location:** `backend/app/cli/iteration_coordinator.py:1630`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass`

## Description

Diagnostic evidence shared across selection, confirmation and dispatch in one poll.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `task` | `int \| None` | `None` | — |
| `pm_contact` | `str \| None` | `None` | — |
| `pending_pm_contact` | `str \| None` | `None` | — |
| `_role_contacts` | `dict[tuple[str, int, int \| None, tuple[str \| None, str \| None] \| None], str \| None]` | `field(default_factory=dict, init=False, repr=False)` | — |
| `_team_contacts` | `dict[tuple[str, int, str \| None, str \| None], str \| None]` | `field(default_factory=dict, init=False, repr=False)` | — |
| `_role_profiles` | `dict[tuple[str, int], int]` | `field(default_factory=dict, init=False, repr=False)` | — |
| `_profile_actors` | `dict[tuple[str, int], tuple[int, tuple[str \| None, str \| None] \| None]]` | `field(default_factory=dict, init=False, repr=False)` | — |
| `_queue_causes` | `dict[_QueueCause, object]` | `field(default_factory=dict, init=False, repr=False)` | — |
| `_queue_identity_readable` | `bool` | `field(default=True, init=False, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `begin_selection` | `()` | — | — |
| `record_queue_cause` | `(group, task, team, row, role, contact, required, missing)` | — | — |
| `finalize_queue_holds` | `(writer, *, primary = None)` | — | — |
| `observe_role` | `(role, actor_id, contact, *, profile_id = None, team_row = None)` | — | — |
| `team_contact` | `(identity)` | — | — |
| `profile_contact` | `(role, profile_id)` | — | — |
| `discard_profile` | `(role, profile_id)` | — | — |
| `latest_contact` | `(role, contact, *, pm_contact = None)` | — | — |
| `_corroborates_profile` | `(members, role, identity)` | `@staticmethod` | — |
| `finalize_hold` | `(hold, writer)` | — | — |
| `pm_access_hold` | `(corrective_action, *, task = None)` | — | — |
| `check_writer` | *(async)* `(writer, clock)` | — | — |
| `_observe_pm` | `(contact)` | — | — |
| `observe_team` | `(team, pm_id, now)` | — | — |
| `read_roster` | *(async)* `(call, team, pm, team_now, clock)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PollEvidence (backend/app/cli/iteration_coordinator.py)"]
    n1["tick (backend/app/cli/iteration_coordinator.py)"]
    n2["SavedWork._checks (backend/app/cli/iteration_recovery.py)"]
    n3["test_select_captures_pm_contact_from_team_when_routing_is_unready (backend/tests/test_iteration_coordinator.py)"]
    n4["test_select_does_not_attribute_missing_capability_to_incompatible_pm (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_recovery.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 15 | `_profile_actors`, `_queue_causes`, `_queue_identity_readable`, `_role_contacts`, `_role_profiles`, `_team_contacts`, `pending_pm_contact`, `pm_contact`, `task` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `tick` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `SavedWork._checks` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `test_select_captures_pm_contact_from_team_when_routing_is_unready` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_select_does_not_attribute_missing_capability_to_incompatible_pm` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
