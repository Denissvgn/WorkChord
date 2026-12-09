# admin_elevation Module

**Path:** `backend/app/services/admin_elevation.py`

## Description

Short admin elevation for sensitive writes, and local admin confirmation.

A session elevates with a fresh re-authentication at the identity provider, or,
in a trusted-local workspace, with a single-use code minted on the server
machine. Elevation lasts a fixed time from the moment it is granted and is never
extended by use. Every start, grant and refusal is recorded in the command
audit; failed attempts are limited per person, or per session for local codes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.identity` | `CommandAudit`, `LocalAdminCode`, `WorkspaceAuthorityState`, `WorkspaceMembership` |
| `app.models.user_session` | `UserSession` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `timedelta` |
| `hashlib` | `hashlib` |
| `secrets` | `secrets` |
| `sqlalchemy` | `delete`, `func`, `select`, `update` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/cli/local_admin_code.py"]
    n2["backend/app/config.py"]
    n3["backend/app/http_authority.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/models/user_session.py"]
    n6["backend/app/routers/identity.py"]
    n7["backend/app/services/admin_elevation.py"]
    n8["backend/app/services/identity_service.py"]
    n9["backend/app/utils/time.py"]
    n10["backend/tests/test_admin_step_up.py"]
    n11["backend/tests/test_supplier_quota.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n7
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n4 --> n9
    n5 --> n4
    n5 --> n9
    n6 --> n0
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n7 --> n0
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n9
    n8 --> n0
    n8 --> n2
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n8 --> n9
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n5
    n10 --> n7
    n10 --> n8
    n10 --> n9
    n11 --> n0
    n11 --> n2
    n11 --> n4
    n11 --> n7
    n11 --> n10
    click n0 "../modules/app_authority.md"
    click n1 "../modules/local_admin_code.md"
    click n2 "../modules/config.md"
    click n3 "../modules/http_authority.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/user_session.md"
    click n6 "../modules/routers_identity.md"
    click n7 "../modules/admin_elevation.md"
    click n8 "../modules/identity_service.md"
    click n9 "../modules/time.md"
    click n10 "../modules/test_admin_step_up.md"
    click n11 "../modules/test_supplier_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [local_admin_code](../modules/local_admin_code.md) |
| Inbound | [http_authority](../modules/http_authority.md) |
| Inbound | [routers_identity](../modules/routers_identity.md) |
| Inbound | [identity_service](../modules/identity_service.md) |
| Inbound | [test_admin_step_up](../modules/test_admin_step_up.md) |
| Inbound | [test_supplier_quota](../modules/test_supplier_quota.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [user_session](../modules/user_session.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `now` | `()` | — | — |
| `step_up_enabled` | `()` | — | — |
| `elevation_ends` | `()` | — | — |
| `is_elevated` | `(authority)` | — | Whether this credential's session holds a live elevation. |
| `current_elevation` | `(session)` | — | The session's elevation end while it lasts, else None. |
| `code_digest` | `(code)` | — | — |
| `record` | *(async)* `(db, action, *, principal_id, session_id, method, correlation_id, reason = None, **details)` | — | Add one elevation audit row. The caller commits it, also when refusing. |
| `refuse` | *(async)* `(db, error, *, principal_id, session_id, method, correlation_id)` | — | Record a refused attempt durably, then raise it. |
| `_refusals` | `(*conditions, rate_limited = False)` | — | Count refused attempts in the window matching the conditions, in the database. |
| `_local_session` | `(session_id)` | — | — |
| `_local_workspace` | `()` | — | — |
| `_count` | *(async)* `(db, query)` | — | — |
| `recent_failures` | *(async)* `(db, *, principal_id = None, session_id = None)` | — | Failed attempts in the window: by person, or by session for a local session. |
| `_rate_limited` | `()` | — | — |
| `refuse_if_rate_limited` | *(async)* `(db, *, principal_id, session_id, method, correlation_id)` | — | — |
| `refuse_if_local_codes_rate_limited` | *(async)* `(db, *, session_id, correlation_id)` | — | Limit wrong local codes per browser session and across the workspace. |
| `holds_admin_role` | *(async)* `(db, principal_id)` | — | — |
| `end_elevation` | *(async)* `(db, principal_id)` | — | End every elevation of a person, for example when their admin role is revoked. |
| `mint_local_admin_code` | *(async)* `(db)` | — | Store a new single-use local admin code and return it with its expiry. |
| `confirm_local_admin` | *(async)* `(db, session, code, *, correlation_id)` | — | Confirm a trusted-local session as workspace admin and elevate it. |
