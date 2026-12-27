# ScheduleExplanationDetails Module

**Path:** `frontend/src/components/gantt/ScheduleExplanationDetails.tsx`

## Description

_Auto-generated from `frontend/src/components/gantt/ScheduleExplanationDetails.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask`, `ScheduleDecisionExplanation` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatEffortDays` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `date-fns` | `addDays`, `format`, `parseISO` | — | compiler-dependent |
| `lucide-react` | `AlertTriangle`, `ChevronDown`, `ChevronRight`, `ExternalLink` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ScheduleExplanationDetails` |
| Constants | `t`, `DECISION_BADGE_CLASSES` |
| Module calls | `t = bind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/gantt/ScheduleExplanationDetails.tsx"]
    n2["frontend/src/components/tasks/effortDisplay.test.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/pages/GanttPage.tsx"]
    n5["frontend/src/types/gantt.ts"]
    n6["frontend/src/utils/formatDate.ts"]
    n7["frontend/src/utils/workNumbers.ts"]
    n1 --> n0
    n1 --> n3
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n4 --> n0
    n4 --> n1
    n4 --> n5
    n4 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/ScheduleExplanationDetails.md"
    click n2 "../modules/effortDisplay.test.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/GanttPage.md"
    click n5 "../modules/types_gantt.md"
    click n6 "../modules/formatDate.md"
    click n7 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [effortDisplay.test](../modules/effortDisplay.test.md) |
| Inbound | [GanttPage](../modules/GanttPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ScheduleExplanationDetailsProps](../entities/ScheduleExplanationDetailsProps.md) | Interface | 13 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ScheduleExplanationDetails` | <pre><code>&#40;&#123;&#10;    decisions&#44;&#10;    taskLookup&#44;&#10;    memberVacations&#44;&#10;    workloadBalanced&#44;&#10;    workloadIssues&#44;&#10;    onOpenTask&#44;&#10;&#125;&#58; ScheduleExplanationDetailsProps&#41;</code></pre> | — | — |
