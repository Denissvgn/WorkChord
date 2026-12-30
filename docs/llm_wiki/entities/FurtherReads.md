# FurtherReads

**Location:** `backend/app/services/delivery_time_github.py:110`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_github](../modules/delivery_time_github.md)

## Description

The bounded further requests of one catch-up.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(github: GitHubStatusService, began: float)` | — | — |
| `get` | *(async)* `(path: str) -> dict[str, Any] \| list[Any]` | — | One answer. A failure that is not the item's own ends the further reads. |
| `pages` | *(async)* `(path: str, name: str) -> list[Any]` | — | Every page of a list, or none of it. |
| `answer` | *(async)* `(key: str, read: Awaitable[Any]) -> tuple[Any, Optional[str]]` | `@staticmethod` | What one item answers, or the code that says why it does not. No item stops the next one. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FurtherReads (backend/app/services/delivery_time_github.py)"]
    n1["_PullReads.__init__ (backend/app/services/delivery_time_github.py)"]
    n2["read_further (backend/app/services/delivery_time_github.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/delivery_time_github.md"
    click n1 "../modules/delivery_time_github.md"
    click n2 "../modules/delivery_time_github.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_github](../modules/delivery_time_github.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_PullReads.__init__` | type_reference | [delivery_time_github](../modules/delivery_time_github.md) | — |
| `read_further` | call | [delivery_time_github](../modules/delivery_time_github.md) | 1 |
