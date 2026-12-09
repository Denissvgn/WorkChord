# ProjectAccessNoticeMiddleware

**Location:** `backend/app/project_access.py:74`
**Kind:** Class
**Bases:** —
**Module:** [app_project_access](../modules/app_project_access.md)

## Description

Mark each REST response to an agent without a project role, and explain its refusals.

The authority check leaves the request's authority in the scope state. A response
to such an agent gets the notice header; a 403 or 404 JSON refusal also gets the
notice with its next step as ``access_notice``. Every other response streams through.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(app: ASGIApp)` | — | — |
| `__call__` | *(async)* `(scope: Scope, receive: Receive, send: Send) -> None` | — | — |
| `_send_explained` | *(async)* `(start: Message, notice: dict, body: bytes, send: Send) -> None` | `@staticmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectAccessNoticeMiddleware (backend/app/project_access.py)"]
    n1["backend/app/main.py"]
    n1 --> n0
    click n0 "../modules/app_project_access.md"
    click n1 "../modules/app_main.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [app_project_access](../modules/app_project_access.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `main` | import | [app_main](../modules/app_main.md) | — |
