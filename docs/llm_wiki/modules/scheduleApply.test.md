# scheduleApply.test Module

**Path:** `frontend/src/features/planningMasters/scheduleApply.test.ts`

## Description

_Auto-generated from `frontend/src/features/planningMasters/scheduleApply.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/gantt` | `CapacityIssue` | Declaration | erased |
| `./scheduleApply` | `ScheduleCalculation` | Specifier | compiler-dependent |
| `./scheduleApply` | `listsOverflow`, `reasonToSend`, `scheduleApplyState` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `REASON`, `OVERFLOW` |
| Module calls | `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/planningMasters/scheduleApply.test.ts"]
    n1["frontend/src/features/planningMasters/scheduleApply.ts"]
    n2["frontend/src/types/gantt.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/scheduleApply.test.md"
    click n1 "../modules/scheduleApply.md"
    click n2 "../modules/types_gantt.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [scheduleApply](../modules/scheduleApply.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
