# admin_key_usage Module

**Path:** `backend/app/services/admin_key_usage.py`

## Description

Record when the static admin key is used and what kind of client used it.

The static key stays the break-glass and automation credential. Its use is
made visible to workspace admins: the time of the last request made with it
and the kind of client, derived from the User-Agent. The key value and the
full User-Agent are never stored or logged.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.identity` | `WorkspaceAuthorityState` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `timedelta` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/http_authority.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/routers/identity.py"]
    n5["backend/app/services/admin_key_usage.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/test_admin_key_break_glass.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n6
    n7 --> n1
    n7 --> n3
    n7 --> n5
    n7 --> n6
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/http_authority.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/routers_identity.md"
    click n5 "../modules/admin_key_usage.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_admin_key_break_glass.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [http_authority](../modules/http_authority.md) |
| Inbound | [routers_identity](../modules/routers_identity.md) |
| Inbound | [test_admin_key_break_glass](../modules/test_admin_key_break_glass.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [time](../modules/time.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `admin_key_client_kind` | `(user_agent)` | — | Classify the client from its User-Agent: cli, script, browser or other. |
| `admin_key_use_due` | `(state, kind, now)` | — | — |
| `record_admin_key_use` | *(async)* `(db, user_agent)` | — | Note a request made with a valid static key, throttled. |
| `admin_key_usage` | *(async)* `(db)` | — | What an admin may read about the key: whether it is set and its last use. |
