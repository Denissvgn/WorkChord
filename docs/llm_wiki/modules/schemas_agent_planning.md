# agent_planning Module

**Path:** `backend/app/schemas/agent_planning.py`

## Description

Schemas for idempotent, agent-authenticated PM setup commands.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.agent_team_setup` | `ManifestRuleError` |
| `datetime` | `date` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `ValidationInfo`, `field_validator` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/agent_planning.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/schemas_agent_planning.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (37) |
| Outbound | `backend` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 38 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentPlanningCommandContext](../entities/AgentPlanningCommandContext.md) | 11 | `BaseModel` | Required audit metadata carried by every PM setup command. |
| [AgentPlanningReceipt](../entities/AgentPlanningReceipt.md) | 35 | `BaseModel` | Exact durable response stored for one PM setup mutation. |
| [AgentScheduleCommand](../entities/AgentScheduleCommand.md) | 50 | `BaseModel` | Optimistic scheduling command bound to observed task versions. |
| [AgentScheduleTaskState](../entities/AgentScheduleTaskState.md) | 74 | `BaseModel` | One task state produced by schedule preview or apply. |
| [AgentScheduleResult](../entities/AgentScheduleResult.md) | 84 | `BaseModel` | Schedule outcome plus the complete optimistic task-version token set. |
