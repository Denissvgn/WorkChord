# scheduleApply Module

**Path:** `frontend/src/features/planningMasters/scheduleApply.ts`

## Description

/**
 * Decides whether a calculated schedule can be applied. One answer of the server decides it: the one the last
 * Calculate brought, as long as it was asked with the reason that would be sent now and the iteration still has
 * the revision it was asked for.
 */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/gantt` | `CapacityIssue`, `SchedulePreviewResponse` | Declaration | erased |
| `./scheduleCapacityIssues` | `blockingCapacityIssues` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ScheduleApplyState`, `ScheduleCalculation`, `listsOverflow`, `reasonToSend`, `scheduleApplyState` |
| Constants | `COMMITTED_OVERFLOW`, `REBASELINE_REASON_MIN_LENGTH` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n1["frontend/src/features/planningMasters/scheduleApply.test.ts"]
    n2["frontend/src/features/planningMasters/scheduleApply.ts"]
    n3["frontend/src/features/planningMasters/scheduleCapacityIssues.ts"]
    n4["frontend/src/types/gantt.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n4
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/PlanScheduleSection.md"
    click n1 "../modules/scheduleApply.test.md"
    click n2 "../modules/scheduleApply.md"
    click n3 "../modules/scheduleCapacityIssues.md"
    click n4 "../modules/types_gantt.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanScheduleSection](../modules/PlanScheduleSection.md) |
| Inbound | [scheduleApply.test](../modules/scheduleApply.test.md) |
| Outbound | [scheduleCapacityIssues](../modules/scheduleCapacityIssues.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ScheduleCalculation](../entities/ScheduleCalculation.md) | Interface | 15 | — | What the last Calculate brought. |
| [ScheduleApplyState](../entities/ScheduleApplyState.md) | Type alias | 27 | <pre><code>&#124; &#39;available&#39; &#124; &#39;readOnly&#39; &#124; &#39;pending&#39; &#124; &#39;planReading&#39; &#124; &#39;planUnread&#39; &#124; &#39;planChanged&#39; &#124; &#39;blocked&#39;&#10;    &#124; &#39;reasonForbidden&#39; &#124; &#39;reasonRemoved&#39; &#124; &#39;reasonUnchecked&#39; &#124; &#39;needsReason&#39; &#124; &#39;stillBlocked&#39; &#124; &#39;failed&#39;</code></pre> | `available`, or the first cause that keeps Apply off. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `listsOverflow` | `(issues: CapacityIssue[] = []) -> boolean` | — | — |
| `reasonToSend` | `(typed: string, offered: boolean) -> string \| null` | — | The reason that goes with a calculation and its apply: the typed text without surrounding spaces, when the plan |
| `scheduleApplyState` | <pre><code>&#40;&#123; calculation&#44; typed&#44; revision&#44; planMarkedChanged&#44; planReading&#44; readOnly&#44; pending &#125;&#58; &#123;&#10;    calculation&#58; ScheduleCalculation&#59;&#10;    &#47;&#42;&#42; The reason field as it stands&#46; &#42;&#47;&#10;    typed&#58; string&#59;&#10;    &#47;&#42;&#42; The iteration revision the page holds now&#46; &#42;&#47;&#10;    revision&#58; number &#124; undefined&#59;&#10;    &#47;&#42;&#42; The page&#39;s read of the plan is marked changed&#58; a change or a failed read&#44; with no successful read since&#46; &#42;&#47;&#10;    planMarkedChanged&#58; boolean&#59;&#10;    &#47;&#42;&#42; The plan is being read at this moment&#46; &#42;&#47;&#10;    planReading&#58; boolean&#59;&#10;    readOnly&#58; boolean&#59;&#10;    pending&#58; boolean&#59;&#10;&#125;&#41; &#45;&#62; ScheduleApplyState</code></pre> | — | — |
