# scheduling_rules_service Module

**Path:** `backend/app/services/scheduling_rules_service.py`

## Description

Scheduling Rules Service - evaluates scheduling rules.

The checked-in YAML file holds read-only defaults. A workspace-wide override is
stored as JSON in the system settings table, so the server never writes files.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `commit_or_flush` |
| `app.models.system_settings` | `SystemSetting` |
| `ast` | `ast` |
| `dataclasses` | `dataclass`, `field` |
| `datetime` | `date` |
| `json` | `json` |
| `logging` | `logging` |
| `math` | `math` |
| `operator` | `operator` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sqlalchemy` | `delete`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Callable`, `Optional` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/models/system_settings.py"]
    n2["backend/app/routers/scheduling_rules.py"]
    n3["backend/app/services/scheduler_service.py"]
    n4["backend/app/services/scheduling_rules_service.py"]
    n5["backend/tests/test_scheduling_rules_storage.py"]
    n2 --> n4
    n3 --> n0
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n4
    click n0 "../modules/commands.md"
    click n1 "../modules/models_system_settings.md"
    click n2 "../modules/routers_scheduling_rules.md"
    click n3 "../modules/scheduler_service.md"
    click n4 "../modules/scheduling_rules_service.md"
    click n5 "../modules/test_scheduling_rules_storage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_scheduling_rules](../modules/routers_scheduling_rules.md) |
| Inbound | [scheduler_service](../modules/scheduler_service.md) |
| Inbound | [test_scheduling_rules_storage](../modules/test_scheduling_rules_storage.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_system_settings](../modules/models_system_settings.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SortCriterion](../entities/scheduling_rules_service_SortCriterion.md) | 49 | — | A single sort criterion. |
| [SchedulingPass](../entities/scheduling_rules_service_SchedulingPass.md) | 56 | — | A scheduling pass with filter and sort rules. |
| [EffortModifier](../entities/scheduling_rules_service_EffortModifier.md) | 66 | — | An effort modifier rule. |
| [Constraints](../entities/scheduling_rules_service_Constraints.md) | 77 | — | Scheduling constraints. |
| [SchedulingRules](../entities/scheduling_rules_service_SchedulingRules.md) | 88 | — | Complete scheduling rules configuration. |
| [SchedulingRulesService](../entities/SchedulingRulesService.md) | 96 | — | Service for loading and evaluating scheduling rules. |
