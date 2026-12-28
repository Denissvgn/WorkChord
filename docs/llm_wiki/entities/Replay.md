# Replay

**Location:** `backend/tests/test_agent_rationale_replay.py:99`
**Kind:** Class
**Bases:** —
**Module:** [test_agent_rationale_replay](../modules/test_agent_rationale_replay.md)

## Description

_Auto-generated from `Replay` in `backend/tests/test_agent_rationale_replay.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(factory, client: httpx.AsyncClient) -> None` | — | — |
| `send` | *(async)* `(path: str, value: bytes \| None, body: Any, *, command_headers: bool = True) -> tuple[dict, str]` | — | — |
| `stored` | *(async)* `(correlation: str) -> list[dict]` | — | Every record the request left: task events, team apply runs, project updates and command audit rows. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Replay (backend/tests/test_agent_rationale_replay.py)"]
    n1["_replay (backend/tests/test_agent_rationale_replay.py)"]
    n1 --> n0
    click n0 "../modules/test_agent_rationale_replay.md"
    click n1 "../modules/test_agent_rationale_replay.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_agent_rationale_replay](../modules/test_agent_rationale_replay.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_replay` | call | [test_agent_rationale_replay](../modules/test_agent_rationale_replay.md) | 1 |
