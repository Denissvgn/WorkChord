# planCheckpoints.test Module

**Path:** `frontend/src/features/planningMasters/planCheckpoints.test.ts`

## Description

_Auto-generated from `frontend/src/features/planningMasters/planCheckpoints.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../types/iteration` | `IterationPlanningReadinessSummary` | Declaration | erased |
| `./masters` | `PlanReadiness` | Declaration | erased |
| `./planCheckpoints` | `planCheckpointSections` | — | compiler-dependent |
| `./planEvidence` | `checkpointEvidence` | — | compiler-dependent |
| `./planningReturn` | `PLANNING_STEP_IDS` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/planningMasters/masters.ts"]
    n1["frontend/src/features/planningMasters/planCheckpoints.test.ts"]
    n2["frontend/src/features/planningMasters/planCheckpoints.ts"]
    n3["frontend/src/features/planningMasters/planEvidence.ts"]
    n4["frontend/src/features/planningMasters/planningReturn.ts"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/types/iteration.ts"]
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n4
    n2 --> n6
    n3 --> n0
    n3 --> n4
    n3 --> n6
    click n0 "../modules/planningMasters_masters.md"
    click n1 "../modules/planCheckpoints.test.md"
    click n2 "../modules/planCheckpoints.md"
    click n3 "../modules/planEvidence.md"
    click n4 "../modules/planningReturn.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/types_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [planningMasters_masters](../modules/planningMasters_masters.md) |
| Outbound | [planCheckpoints](../modules/planCheckpoints.md) |
| Outbound | [planEvidence](../modules/planEvidence.md) |
| Outbound | [planningReturn](../modules/planningReturn.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
