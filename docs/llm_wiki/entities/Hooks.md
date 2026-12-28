# Hooks

**Location:** `backend/tests/test_iteration_advisory.py:1164`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_advisory](../modules/test_iteration_advisory.md)

## Description

A candidate with a targeted and a full hook, and an advisory journal for it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(tmp, *, host = '', repository = '')` | — | — |
| `write` | `(*answers, head = None, **entry)` | — | — |
| `run` | `(*names, advisory = True)` | — | — |
| `ran` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Hooks (backend/tests/test_iteration_advisory.py)"]
    n1["hooks (backend/tests/test_iteration_advisory.py)"]
    n2["test_a_requirement_that_names_no_hook_refuses_every_call (backend/tests/test_iteration_advisory.py)"]
    n3["test_an_advisory_without_a_list_guards_the_selected_hooks (backend/tests/test_iteration_advisory.py)"]
    n4["test_the_hosts_list_counts_when_the_candidate_drops_its_own (backend/tests/test_iteration_advisory.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_iteration_advisory.md"
    click n1 "../modules/test_iteration_advisory.md"
    click n2 "../modules/test_iteration_advisory.md"
    click n3 "../modules/test_iteration_advisory.md"
    click n4 "../modules/test_iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_advisory](../modules/test_iteration_advisory.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `hooks` | call | [test_iteration_advisory](../modules/test_iteration_advisory.md) | 1 |
| `test_a_requirement_that_names_no_hook_refuses_every_call` | call | [test_iteration_advisory](../modules/test_iteration_advisory.md) | 1 |
| `test_an_advisory_without_a_list_guards_the_selected_hooks` | call | [test_iteration_advisory](../modules/test_iteration_advisory.md) | 1 |
| `test_the_hosts_list_counts_when_the_candidate_drops_its_own` | call | [test_iteration_advisory](../modules/test_iteration_advisory.md) | 1 |
