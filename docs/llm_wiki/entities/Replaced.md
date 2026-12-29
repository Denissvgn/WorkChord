# Replaced

**Location:** `scripts/ci/tests/test_frontend_parts.py:78`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_frontend_parts](../modules/test_frontend_parts.md)

## Description

main() with RunReceipt.run replaced: it records each command and writes what vitest would write.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `run_part` | `(*arguments, full = FULL, shards = SHARDS, suites = None, tree = (), seconds = None, used = 0, environ = None, times = None)` | — | — |
| `command` | `(result, label)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Replaced (scripts/ci/tests/test_frontend_parts.py)"]
    n1["unittest.TestCase"]
    n2["Parts (scripts/ci/tests/test_frontend_parts.py)"]
    n3["Warnings (scripts/ci/tests/test_frontend_parts.py)"]
    n4["WorkflowShape (scripts/ci/tests/test_frontend_parts.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_frontend_parts.md"
    click n2 "../modules/test_frontend_parts.md"
    click n3 "../modules/test_frontend_parts.md"
    click n4 "../modules/test_frontend_parts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_frontend_parts](../modules/test_frontend_parts.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
| Subclass | `Parts` | [test_frontend_parts](../modules/test_frontend_parts.md) |
| Subclass | `Warnings` | [test_frontend_parts](../modules/test_frontend_parts.md) |
| Subclass | `WorkflowShape` | [test_frontend_parts](../modules/test_frontend_parts.md) |
