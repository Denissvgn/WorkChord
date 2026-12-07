# local_admin_code Module

**Path:** `backend/app/cli/local_admin_code.py`

## Description

Print a single-use code that confirms a trusted-local browser as workspace admin.

Run on the server machine (or with ``docker compose exec``): having the code
proves access to the machine. The code is valid for five minutes, once. Enter it
in the browser, which sends it to ``POST /api/auth/local-admin/confirm``.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.database` | `async_session_maker`, `close_database` |
| `app.services.admin_elevation` | `mint_local_admin_code` |
| `argparse` | `argparse` |
| `asyncio` | `asyncio` |
| `sys` | `sys` |
| `typing` | `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/local_admin_code.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/config.py"]
    n3["backend/app/database.py"]
    n4["backend/app/services/admin_elevation.py"]
    n5["backend/tests/test_admin_step_up.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n3 --> n1
    n3 --> n2
    n4 --> n2
    n5 --> n0
    n5 --> n2
    n5 --> n4
    click n0 "../modules/local_admin_code.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/config.md"
    click n3 "../modules/app_database.md"
    click n4 "../modules/admin_elevation.md"
    click n5 "../modules/test_admin_step_up.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_admin_step_up](../modules/test_admin_step_up.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [admin_elevation](../modules/admin_elevation.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `build_parser` | `() -> argparse.ArgumentParser` | — | — |
| `issue` | *(async)* `(session_factory = None) -> tuple[str, object]` | — | Store a new code and return it with its expiry. |
| `_run` | *(async)* `() -> int` | — | — |
| `main` | `(argv: Optional[list[str]] = None) -> int` | — | — |
