# CommandState

**Location:** `backend/app/commands.py:15`
**Kind:** Class
**Bases:** —
**Module:** [commands](../modules/commands.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `CommandState` in `backend/app/commands.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `mode` | `Literal['apply', 'preview']` | `'apply'` | — |
| `iterations` | `dict[int, int]` | `field(default_factory=dict)` | — |
| `versioned_iterations` | `set[int]` | `field(default_factory=set)` | — |
| `missing_revision_observations` | `set[tuple[str, str, int]]` | `field(default_factory=set)` | — |
| `snapshots` | `set[int \| tuple[str, int]]` | `field(default_factory=set)` | — |
| `tasks` | `dict[int, int]` | `field(default_factory=dict)` | — |
| `backlog_projects` | `set[int]` | `field(default_factory=set)` | — |
| `dispatch_queue_revisions` | `dict[tuple[int, int, int], str]` | `field(default_factory=dict)` | — |
| `worker_blockers` | `set[tuple[int, int, int, str]]` | `field(default_factory=set)` | — |
| `failed` | `bool` | `False` | — |
| `verified_publishers` | `set[tuple[int, int, int, int]]` | `field(default_factory=set)` | — |
| `owner_acceptance_overrides` | `set[tuple[int, int, int, int]]` | `field(default_factory=set)` | — |
| `own_work_acceptances` | `set[tuple[int, int, int]]` | `field(default_factory=set)` | — |
| `owner_acceptance_tasks` | `set[int]` | `field(default_factory=set)` | — |
| `evidence_returns` | `set[tuple[int, int]]` | `field(default_factory=set)` | — |
| `postponement_transitions` | `set[int]` | `field(default_factory=set)` | — |
| `context_changes` | `set[int]` | `field(default_factory=set)` | — |
| `reopened_tasks` | `dict[int, str]` | `field(default_factory=dict)` | — |
| `reopen_rollups` | `set[tuple[int \| None, int, str, str]]` | `field(default_factory=set)` | — |
| `routing_checks` | `dict[int, Any]` | `field(default_factory=dict)` | — |
| `planning_revision` | `int \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CommandState (backend/app/commands.py)"]
    n1["command_transaction (backend/app/commands.py)"]
    n2["current_command (backend/app/commands.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/commands.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/commands.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [commands](../modules/commands.md) | 0 | `backlog_projects`, `context_changes`, `dispatch_queue_revisions`, `evidence_returns`, `failed`, `iterations`, `missing_revision_observations`, `mode`, `own_work_acceptances`, `owner_acceptance_overrides`, `owner_acceptance_tasks`, `planning_revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `command_transaction` | call | [commands](../modules/commands.md) | 1 |
| `current_command` | type_reference | [commands](../modules/commands.md) | — |
