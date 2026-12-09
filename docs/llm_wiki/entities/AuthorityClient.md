# AuthorityClient

**Location:** `backend/tests/support/authority.py:128`
**Kind:** Class
**Bases:** —
**Module:** [support_authority](../modules/support_authority.md)

## Description

A client wrapper that sends every request as one registered authority.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(client: httpx.AsyncClient, authority: Authority, key: str, agent_key: str \| None = None)` | — | — |
| `request` | *(async)* `(method: str, url: str, *, headers: Mapping[str, str] \| None = None, **kwargs: Any) -> httpx.Response` | — | — |
| `get` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `head` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `options` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `post` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `put` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `patch` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |
| `delete` | *(async)* `(url: str, **kwargs: Any) -> httpx.Response` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AuthorityClient (backend/tests/support/authority.py)"]
    n1["as_authority (backend/tests/support/authority.py)"]
    n1 --> n0
    click n0 "../modules/support_authority.md"
    click n1 "../modules/support_authority.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [support_authority](../modules/support_authority.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `as_authority` | call | [support_authority](../modules/support_authority.md) | 1 |
| `as_authority` | type_reference | [support_authority](../modules/support_authority.md) | — |
