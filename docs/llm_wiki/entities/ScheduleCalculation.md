# ScheduleCalculation

**Location:** `frontend/src/features/planningMasters/scheduleApply.ts:15`
**Kind:** Interface
**Bases:** —
**Module:** [scheduleApply](../modules/scheduleApply.md)

## Description

What the last Calculate brought.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `preview` | `SchedulePreviewResponse` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |
| `offered` | `boolean` | Yes | — | — |
| `forbidden` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ScheduleCalculation (frontend/src/features/planningMasters/scheduleApply.ts)"]
    n1["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n2["frontend/src/features/planningMasters/scheduleApply.test.ts"]
    n3["scheduleApplyState (frontend/src/features/planningMasters/scheduleApply.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/scheduleApply.md"
    click n1 "../modules/PlanScheduleSection.md"
    click n2 "../modules/scheduleApply.test.md"
    click n3 "../modules/scheduleApply.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduleApply](../modules/scheduleApply.md) | 0 | `forbidden`, `offered`, `preview`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanScheduleSection` | import | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `scheduleApply.test` | import | [scheduleApply.test](../modules/scheduleApply.test.md) | — |
| `scheduleApplyState` | type_reference | [scheduleApply](../modules/scheduleApply.md) | — |
