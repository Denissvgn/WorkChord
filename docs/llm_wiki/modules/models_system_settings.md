# system_settings Module

**Path:** `backend/app/models/system_settings.py`

## Description

Runtime system settings model.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `Boolean`, `Index`, `Integer`, `JSON`, `String`, `Text`, `UniqueConstraint` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/demo_workspace.py"]
    n1["backend/app/database.py"]
    n2["backend/app/demo_mode.py"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/models/system_settings.py"]
    n5["backend/app/services/system_settings_service.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/database/test_schema_behavior.py"]
    n8["backend/tests/database_migration/test_postgresql_transfer.py"]
    n9["backend/tests/test_demo_workspace.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n6
    n1 --> n2
    n2 --> n4
    n3 --> n4
    n4 --> n1
    n4 --> n6
    n5 --> n4
    n7 --> n4
    n7 --> n6
    n8 --> n4
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n4
    n9 --> n6
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_mode.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/models_system_settings.md"
    click n5 "../modules/system_settings_service.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_schema_behavior.md"
    click n8 "../modules/test_postgresql_transfer.md"
    click n9 "../modules/test_demo_workspace.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [demo_workspace](../modules/demo_workspace.md) |
| Inbound | [demo_mode](../modules/demo_mode.md) |
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [system_settings_service](../modules/system_settings_service.md) |
| Inbound | [test_schema_behavior](../modules/test_schema_behavior.md) |
| Inbound | [test_postgresql_transfer](../modules/test_postgresql_transfer.md) |
| Inbound | [test_demo_workspace](../modules/test_demo_workspace.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SystemSetting](../entities/SystemSetting.md) | 12 | `Base` | One catalogued runtime configuration value. |
