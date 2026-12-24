# ModelCardRefusedError

**Location:** `backend/app/services/model_card_service.py:70`
**Kind:** Class
**Bases:** `Exception`
**Module:** [model_card_service](../modules/model_card_service.md)

## Description

A request whose body is well formed but names something that does not exist.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(field: str, message: str, *, more: list[tuple[str, str]] \| None = None)` | — | — |
| `detail` | `() -> list[dict[str, Any]]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardRefusedError (backend/app/services/model_card_service.py)"]
    n1["Exception"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/routers/agent_catalog.py"]
    n4["ModelCardService._comparable (backend/app/services/model_card_service.py)"]
    n5["ModelCardService._entries (backend/app/services/model_card_service.py)"]
    n6["backend/tests/test_model_command_audit.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/model_card_service.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/model_card_service.md"
    click n5 "../modules/model_card_service.md"
    click n6 "../modules/test_model_command_audit.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [model_card_service](../modules/model_card_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `agent_catalog` | import | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService._comparable` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `ModelCardService._entries` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `test_model_command_audit` | import | [test_model_command_audit](../modules/test_model_command_audit.md) | — |
