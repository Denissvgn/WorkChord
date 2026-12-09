# scheduling_rules Module

**Path:** `backend/app/routers/scheduling_rules.py`

## Description

Scheduling rules API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.scheduling_rules` | `SchedulingRulesSchema`, `SchedulingRulesResponse` |
| `app.services.scheduling_rules_service` | `SchedulingRulesService` |
| `app.settings_read` | `require_settings_access` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `status` |
| `logging` | `logging` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/main.py"]
    n2["backend/app/routers/__init__.py"]
    n3["backend/app/routers/scheduling_rules.py"]
    n4["backend/app/schemas/common.py"]
    n5["backend/app/schemas/scheduling_rules.py"]
    n6["backend/app/services/scheduling_rules_service.py"]
    n7["backend/app/settings_read.py"]
    n1 --> n0
    n1 --> n3
    n2 --> n3
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    click n0 "../modules/app_database.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/routers___init__.md"
    click n3 "../modules/routers_scheduling_rules.md"
    click n4 "../modules/schemas_common.md"
    click n5 "../modules/schemas_scheduling_rules.md"
    click n6 "../modules/scheduling_rules_service.md"
    click n7 "../modules/settings_read.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Inbound | [routers___init__](../modules/routers___init__.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [schemas_common](../modules/schemas_common.md) |
| Outbound | [schemas_scheduling_rules](../modules/schemas_scheduling_rules.md) |
| Outbound | [scheduling_rules_service](../modules/scheduling_rules_service.md) |
| Outbound | [settings_read](../modules/settings_read.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_rules_service` | `() -> SchedulingRulesService` | — | Get scheduling rules service singleton. |
| `get_scheduling_rules` | *(async)* `(db: AsyncSession = Depends(get_db))` | `@router.get('/scheduling-rules', response_model=SchedulingRulesResponse)` | Get current scheduling rules configuration. |
| `update_scheduling_rules` | *(async)* `(rules: SchedulingRulesSchema, db: AsyncSession = Depends(get_db))` | `@router.put('/scheduling-rules', response_model=SchedulingRulesResponse)` | Store the workspace-wide scheduling rules override in the database. |
| `reset_scheduling_rules` | *(async)* `(db: AsyncSession = Depends(get_db))` | `@router.post('/scheduling-rules/reset', response_model=SchedulingRulesResponse)` | Delete the stored override so the default rules apply again. |
