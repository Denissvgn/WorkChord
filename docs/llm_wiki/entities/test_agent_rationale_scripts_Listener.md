# Listener

**Location:** `backend/tests/test_agent_rationale_scripts.py:68`
**Kind:** Class
**Bases:** —
**Module:** [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md)

## Description

A local HTTP server that keeps each request and answers the next canned body.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(answers: list[dict]) -> None` | — | — |
| `__enter__` | `() -> 'Listener'` | — | — |
| `__exit__` | `(*args) -> None` | — | — |
| `header` | `(index: int, name: str) -> str \| None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Listener (backend/tests/test_agent_rationale_scripts.py)"]
    n1["_send_to_application (backend/tests/test_agent_rationale_scripts.py)"]
    n2["Listener.__enter__ (backend/tests/test_agent_rationale_scripts.py)"]
    n3["test_the_card_import_stores_the_reason_of_the_command_line (backend/tests/test_agent_rationale_scripts.py)"]
    n4["test_the_team_apply_stores_the_reason_of_the_command_line (backend/tests/test_agent_rationale_scripts.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_agent_rationale_scripts.md"
    click n1 "../modules/test_agent_rationale_scripts.md"
    click n2 "../modules/test_agent_rationale_scripts.md"
    click n3 "../modules/test_agent_rationale_scripts.md"
    click n4 "../modules/test_agent_rationale_scripts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_send_to_application` | type_reference | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) | — |
| `Listener.__enter__` | type_reference | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) | — |
| `test_the_card_import_stores_the_reason_of_the_command_line` | call | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) | 1 |
| `test_the_team_apply_stores_the_reason_of_the_command_line` | call | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) | 1 |
