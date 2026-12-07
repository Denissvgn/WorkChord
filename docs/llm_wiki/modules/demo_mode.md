# demo_mode Module

**Path:** `backend/app/demo_mode.py`

## Description

The demo workspace: a throwaway server whose admin credential is published on purpose.

The credential below is not a secret. It is printed in the documentation so that
a person or an agent can sign in to a disposable demo server and look at every
admin state. Three things keep it away from a real server:

* the settings refuse to load when the configured admin key is this value and
  ``WORKCHORD_DEMO_MODE`` is not ``true``, so such a server never starts;
* the key check refuses it again whenever demo mode is off;
* a server in demo mode refuses to start on a database that does not carry the
  demo marker, a ``system_settings`` row only the demo seed writes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.system_settings` | `SystemSetting` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/demo_workspace.py"]
    n1["backend/app/config.py"]
    n2["backend/app/database.py"]
    n3["backend/app/demo_mode.py"]
    n4["backend/app/models/system_settings.py"]
    n5["backend/app/security.py"]
    n6["backend/tests/test_demo_workspace.py"]
    n7["scripts/demo/start_demo_workspace.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n3 --> n4
    n4 --> n2
    n5 --> n1
    n5 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n7 --> n3
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/config.md"
    click n2 "../modules/app_database.md"
    click n3 "../modules/demo_mode.md"
    click n4 "../modules/models_system_settings.md"
    click n5 "../modules/security.md"
    click n6 "../modules/test_demo_workspace.md"
    click n7 "../modules/start_demo_workspace.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [demo_workspace](../modules/demo_workspace.md) |
| Inbound | [config](../modules/config.md) |
| Inbound | [app_database](../modules/app_database.md) |
| Inbound | [security](../modules/security.md) |
| Inbound | [test_demo_workspace](../modules/test_demo_workspace.md) |
| Inbound | [start_demo_workspace](../modules/start_demo_workspace.md) |
| Outbound | [models_system_settings](../modules/models_system_settings.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DemoWorkspaceRefusal](../entities/DemoWorkspaceRefusal.md) | 24 | `RuntimeError` | A demo seed or a demo-mode start was refused; the message says why. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `is_demo_admin_key` | `(value: str) -> bool` | — | — |
| `has_demo_marker` | *(async)* `(db: 'AsyncSession') -> bool` | — | — |
| `assert_demo_database` | *(async)* `(db: 'AsyncSession') -> None` | — | Refuse to serve in demo mode from a database that was not seeded as a demo. |
