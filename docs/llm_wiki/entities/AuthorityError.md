# AuthorityError

**Location:** `backend/app/authority.py:22`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [authority](../modules/authority.md)

## Description

_Auto-generated from `AuthorityError` in `backend/app/authority.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code = 'permission_denied', message = 'You do not have permission for this action.', status = 403, *, extra = None)` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AuthorityError (backend/app/authority.py)"]
    n1["RuntimeError"]
    n2["_check_bulk_write (backend/app/authority.py)"]
    n3["_guard_bulk_project_review_policy (backend/app/authority.py)"]
    n4["authorize_domain_writes (backend/app/authority.py)"]
    n5["require_owner_override (backend/app/authority.py)"]
    n6["require_project (backend/app/authority.py)"]
    n7["scope_orm_operation (backend/app/authority.py)"]
    n8["lock_iterations (backend/app/commands.py)"]
    n9["_agent_admin_session_context (backend/app/http_authority.py)"]
    n10["enforce_http_authority (backend/app/http_authority.py)"]
    n11["refuse_agent_session_writes (backend/app/http_authority.py)"]
    n12["require_step_up (backend/app/http_authority.py)"]
    n13["require_workspace_admin_authority (backend/app/http_authority.py)"]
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
    click n0 "../modules/authority.md"
    click n2 "../modules/authority.md"
    click n3 "../modules/authority.md"
    click n4 "../modules/authority.md"
    click n5 "../modules/authority.md"
    click n6 "../modules/authority.md"
    click n7 "../modules/authority.md"
    click n8 "../modules/commands.md"
    click n9 "../modules/http_authority.md"
    click n10 "../modules/http_authority.md"
    click n11 "../modules/http_authority.md"
    click n12 "../modules/http_authority.md"
    click n13 "../modules/http_authority.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [authority](../modules/authority.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_bulk_write` | call | [authority](../modules/authority.md) | 4 |
| `_guard_bulk_project_review_policy` | call | [authority](../modules/authority.md) | 2 |
| `authorize_domain_writes` | call | [authority](../modules/authority.md) | 15 |
| `require_owner_override` | call | [authority](../modules/authority.md) | 1 |
| `require_project` | call | [authority](../modules/authority.md) | 2 |
| `scope_orm_operation` | call | [authority](../modules/authority.md) | 3 |
| `lock_iterations` | call | [commands](../modules/commands.md) | 1 |
| `_agent_admin_session_context` | call | [http_authority](../modules/http_authority.md) | 1 |
| `enforce_http_authority` | call | [http_authority](../modules/http_authority.md) | 12 |
| `refuse_agent_session_writes` | call | [http_authority](../modules/http_authority.md) | 1 |
| `require_step_up` | call | [http_authority](../modules/http_authority.md) | 2 |
| `require_workspace_admin_authority` | call | [http_authority](../modules/http_authority.md) | 2 |

> References: showing 12 of 129 logical references; 117 omitted by the 12-row generated summary limit.
