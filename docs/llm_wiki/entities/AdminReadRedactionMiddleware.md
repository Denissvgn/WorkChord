# AdminReadRedactionMiddleware

**Location:** `backend/app/admin_read.py:161`
**Kind:** Class
**Bases:** —
**Module:** [admin_read](../modules/admin_read.md)

## Description

Pass every admin:read response through ``redact_admin_read``.

Only requests that the authority check marked as admin reads are buffered;
every other response streams through untouched. A marked response that is
not JSON is withheld rather than sent unredacted.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(app: ASGIApp)` | — | — |
| `__call__` | *(async)* `(scope: Scope, receive: Receive, send: Send) -> None` | — | — |
| `_send_redacted` | *(async)* `(start: Message, body: bytes, send: Send) -> None` | `@staticmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdminReadRedactionMiddleware (backend/app/admin_read.py)"]
    n1["backend/app/main.py"]
    n1 --> n0
    click n0 "../modules/admin_read.md"
    click n1 "../modules/app_main.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [admin_read](../modules/admin_read.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `main` | import | [app_main](../modules/app_main.md) | — |
