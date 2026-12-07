# DemoWorkspaceRefusal

**Location:** `backend/app/demo_mode.py:24`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [demo_mode](../modules/demo_mode.md)

## Description

A demo seed or a demo-mode start was refused; the message says why.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DemoWorkspaceRefusal (backend/app/demo_mode.py)"]
    n1["RuntimeError"]
    n2["refuse_unless_empty (backend/app/cli/demo_workspace.py)"]
    n3["assert_demo_database (backend/app/demo_mode.py)"]
    n4["backend/tests/test_demo_workspace.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/demo_mode.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/demo_mode.md"
    click n4 "../modules/test_demo_workspace.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [demo_mode](../modules/demo_mode.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `refuse_unless_empty` | call | [demo_workspace](../modules/demo_workspace.md) | 2 |
| `assert_demo_database` | call | [demo_mode](../modules/demo_mode.md) | 1 |
| `test_demo_workspace` | import | [test_demo_workspace](../modules/test_demo_workspace.md) | — |
