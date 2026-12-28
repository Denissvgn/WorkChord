# AdvisoryHold

**Location:** `backend/app/cli/iteration_advisory.py:50`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

The advisory needs someone's step; the message names who.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, owner: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdvisoryHold (backend/app/cli/iteration_advisory.py)"]
    n1["Hold"]
    n2["_accept_answer (backend/app/cli/iteration_advisory.py)"]
    n3["_ask_question (backend/app/cli/iteration_advisory.py)"]
    n4["_check_assessment (backend/app/cli/iteration_advisory.py)"]
    n5["_check_plan (backend/app/cli/iteration_advisory.py)"]
    n6["_current_round (backend/app/cli/iteration_advisory.py)"]
    n7["_fill_round (backend/app/cli/iteration_advisory.py)"]
    n8["_gate (backend/app/cli/iteration_advisory.py)"]
    n9["_note_events (backend/app/cli/iteration_advisory.py)"]
    n10["_open_gate (backend/app/cli/iteration_advisory.py)"]
    n11["_owned (backend/app/cli/iteration_advisory.py)"]
    n12["_proceed_without (backend/app/cli/iteration_advisory.py)"]
    n13["_require_event (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/iteration_advisory.md"
    click n2 "../modules/iteration_advisory.md"
    click n3 "../modules/iteration_advisory.md"
    click n4 "../modules/iteration_advisory.md"
    click n5 "../modules/iteration_advisory.md"
    click n6 "../modules/iteration_advisory.md"
    click n7 "../modules/iteration_advisory.md"
    click n8 "../modules/iteration_advisory.md"
    click n9 "../modules/iteration_advisory.md"
    click n10 "../modules/iteration_advisory.md"
    click n11 "../modules/iteration_advisory.md"
    click n12 "../modules/iteration_advisory.md"
    click n13 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_accept_answer` | call | [iteration_advisory](../modules/iteration_advisory.md) | 2 |
| `_ask_question` | call | [iteration_advisory](../modules/iteration_advisory.md) | 2 |
| `_check_assessment` | call | [iteration_advisory](../modules/iteration_advisory.md) | 4 |
| `_check_plan` | call | [iteration_advisory](../modules/iteration_advisory.md) | 4 |
| `_current_round` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_fill_round` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_gate` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_note_events` | call | [iteration_advisory](../modules/iteration_advisory.md) | 3 |
| `_open_gate` | call | [iteration_advisory](../modules/iteration_advisory.md) | 2 |
| `_owned` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_proceed_without` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_require_event` | call | [iteration_advisory](../modules/iteration_advisory.md) | 2 |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
