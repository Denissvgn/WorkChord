# PlanReadiness

**Location:** `frontend/src/features/planningMasters/masters.ts:8`
**Kind:** Interface
**Bases:** —
**Module:** [planningMasters_masters](../modules/planningMasters_masters.md)

## Description

_Auto-generated from `PlanReadiness` in `frontend/src/features/planningMasters/masters.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iterationCount` | `number` | Yes | — | — |
| `hasCurrentIteration` | `boolean` | Yes | — | — |
| `currentIterationName` | `string` | Yes | — | — |
| `currentIterationStart` | `string` | Yes | — | — |
| `currentIterationEnd` | `string` | Yes | — | — |
| `currentIterationDays` | `number` | Yes | — | — |
| `teamMemberCount` | `number` | Yes | — | — |
| `teamCapacity` | `number` | Yes | — | — |
| `teamMembersNoCap` | `number` | Yes | — | — |
| `taskCount` | `number` | Yes | — | — |
| `tasksWithoutAssignee` | `number` | Yes | — | — |
| `tasksWithoutEffort` | `number` | Yes | — | — |
| `tasksAgentWithoutCapacity` | `number` | No | — | — |
| `tasksAgentDefinitionGaps` | `number` | No | — | — |
| `teamAgentCount` | `number` | No | — | — |
| `hasGanttSchedule` | `boolean` | Yes | — | — |
| `ganttLastBuilt` | `string` | Yes | — | — |
| `riskCount` | `number` | Yes | — | — |
| `inboxCount` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PlanReadiness (frontend/src/features/planningMasters/masters.ts)"]
    n1["frontend/src/features/planningMasters/masters.test.ts"]
    n2["derivePlanningRecovery (frontend/src/features/planningMasters/masters.ts)"]
    n3["frontend/src/features/planningMasters/planCheckpoints.test.ts"]
    n4["checkpointEvidence (frontend/src/features/planningMasters/planEvidence.ts)"]
    n5["checkpointOwnerLink (frontend/src/features/planningMasters/planEvidence.ts)"]
    n6["readinessWithServerCounts (frontend/src/features/planningMasters/planEvidence.ts)"]
    n7["frontend/src/features/planningMasters/usePlanningReadiness.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/planningMasters_masters.md"
    click n1 "../modules/planningMasters_masters.test.md"
    click n2 "../modules/planningMasters_masters.md"
    click n3 "../modules/planCheckpoints.test.md"
    click n4 "../modules/planEvidence.md"
    click n5 "../modules/planEvidence.md"
    click n6 "../modules/planEvidence.md"
    click n7 "../modules/usePlanningReadiness.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [planningMasters_masters](../modules/planningMasters_masters.md) | 0 | `currentIterationDays`, `currentIterationEnd`, `currentIterationName`, `currentIterationStart`, `ganttLastBuilt`, `hasCurrentIteration`, `hasGanttSchedule`, `inboxCount`, `iterationCount`, `riskCount`, `taskCount`, `tasksAgentDefinitionGaps` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `masters.test` | import | [planningMasters_masters.test](../modules/planningMasters_masters.test.md) | — |
| `derivePlanningRecovery` | type_reference | [planningMasters_masters](../modules/planningMasters_masters.md) | — |
| `planCheckpoints.test` | import | [planCheckpoints.test](../modules/planCheckpoints.test.md) | — |
| `checkpointEvidence` | type_reference | [planEvidence](../modules/planEvidence.md) | — |
| `checkpointOwnerLink` | type_reference | [planEvidence](../modules/planEvidence.md) | — |
| `readinessWithServerCounts` | type_reference | [planEvidence](../modules/planEvidence.md) | — |
| `usePlanningReadiness` | import | [usePlanningReadiness](../modules/usePlanningReadiness.md) | — |
