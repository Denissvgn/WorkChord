# DeliveryStagesWrite

**Location:** `backend/app/schemas/delivery_time.py:121`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryStagesWrite` in `backend/app/schemas/delivery_time.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `something` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `entries` | `list[DeliveryStageReport]` | `entries` | No | No | factory: `list` | max_length=unknown (MAX_REPORT_ENTRIES) | — | — |
| `void` | `list[DeliveryStageKey]` | `void` | No | No | factory: `list` | max_length=unknown (MAX_REPORT_ENTRIES) | — | Reported entries that count no longer. They stay listed. Needs edit access to the project. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `something` | `() -> 'DeliveryStagesWrite'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryStagesWrite (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_delivery_stages (backend/app/routers/task_domain.py)"]
    n4["DeliveryStagesWrite.something (backend/app/schemas/delivery_time.py)"]
    n5["DeliveryTimeService.record (backend/app/services/delivery_time_service.py)"]
    n6["backend/tests/support/delivery_time_world.py"]
    n7["backend/tests/test_delivery_time_records.py"]
    n8["backend/tests/test_delivery_time_routes.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/schemas_delivery_time.md"
    click n5 "../modules/delivery_time_service.md"
    click n6 "../modules/delivery_time_world.md"
    click n7 "../modules/test_delivery_time_records.md"
    click n8 "../modules/test_delivery_time_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 1 | `entries`, `void` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_delivery_stages` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `DeliveryStagesWrite.something` | type_reference | [schemas_delivery_time](../modules/schemas_delivery_time.md) | — |
| `DeliveryTimeService.record` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `delivery_time_world` | import | [delivery_time_world](../modules/delivery_time_world.md) | — |
| `test_delivery_time_records` | import | [test_delivery_time_records](../modules/test_delivery_time_records.md) | — |
| `test_delivery_time_routes` | import | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | — |
