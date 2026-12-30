# Branches

**Location:** `backend/app/cli/iteration_recovery.py:261`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

## Description

Tells which branch is the attempt's. What is found at the commit can belong to somebody else.

The linked branches are asked. Only without any, the local ones that end at the commit are. The target never counts.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(commit, known, detached, target)` | — | — |
| `changed` | `()` | — | The branches whose uncommitted changes can be the attempt's; None stands for a detached worktree. |
| `stands` | `()` | — | Whether a worktree of the attempt's branch is on the commit. |
| `newer` | `()` | — | The branches whose newer commits can be the attempt's. |
| `claim` | `()` | — | The branch that has something at the remote, what else can be the attempt's, and what follows. |
| `beside` | `(taken)` | — | What is left alone although it holds the commit, or although WorkChord links it. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Branches (backend/app/cli/iteration_recovery.py)"]
    n1["SavedWork._read_branches (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SavedWork._read_branches` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
