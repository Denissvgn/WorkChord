# ScheduleApplyState

**Location:** `frontend/src/features/planningMasters/scheduleApply.ts:27`
**Kind:** Type alias
**Bases:** —
**Module:** [scheduleApply](../modules/scheduleApply.md)
**Target:**

```typescript
| 'available' | 'readOnly' | 'pending' | 'planReading' | 'planUnread' | 'planChanged' | 'blocked'
    | 'reasonForbidden' | 'reasonRemoved' | 'reasonUnchecked' | 'needsReason' | 'stillBlocked' | 'failed'
```

## Description

`available`, or the first cause that keeps Apply off.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ScheduleApplyState (frontend/src/features/planningMasters/scheduleApply.ts)"]
    n1["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n2["scheduleApplyState (frontend/src/features/planningMasters/scheduleApply.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/scheduleApply.md"
    click n1 "../modules/PlanScheduleSection.md"
    click n2 "../modules/scheduleApply.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduleApply](../modules/scheduleApply.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanScheduleSection` | import | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `scheduleApplyState` | type_reference | [scheduleApply](../modules/scheduleApply.md) | — |
