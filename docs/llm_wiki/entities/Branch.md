# Branch

**Location:** `backend/app/cli/iteration_recovery.py:238`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

**Decorators:** `@dataclass`

## Description

One branch, seen from the saved commit.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `name` | `str` | *required* | — |
| `link` | `str \| None` | `None` | — |
| `end` | `str \| None` | `None` | — |
| `tree` | `str \| None` | `None` | — |
| `head` | `str \| None` | `None` | — |
| `place` | `str \| None` | `None` | — |
| `pulls` | `list` | `field(default_factory=list)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `holds` | `()` | `@property` | — |
| `published` | `()` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Branch (backend/app/cli/iteration_recovery.py)"]
    n1["SavedWork._read_branches (backend/app/cli/iteration_recovery.py)"]
    n2["SavedWork._read_remote (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
    click n2 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 2 | `end`, `head`, `link`, `name`, `place`, `pulls`, `tree` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SavedWork._read_branches` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `SavedWork._read_remote` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
