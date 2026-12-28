# PlanOwnerApprovals Module

**Path:** `frontend/src/components/planning/PlanOwnerApprovals.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/PlanOwnerApprovals.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/planningMasters/planningReturn` | `withPlanReturn` | — | compiler-dependent |
| `../../features/planningMasters/usePlanningNavigationSummary` | `planningNavigationSummaryKey` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/task` | `OwnerApprovalGate` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `LoaderCircle` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PlanOwnerApprovals` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/planning/PlanBlockersSection.tsx"]
    n2["frontend/src/components/planning/PlanOwnerApprovals.tsx"]
    n3["frontend/src/features/planningMasters/planningReturn.ts"]
    n4["frontend/src/features/planningMasters/usePlanningNavigationSummary.ts"]
    n5["frontend/src/features/scope/useScopeLink.ts"]
    n6["frontend/src/services/iterationService.ts"]
    n7["frontend/src/types/task.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n4 --> n3
    n4 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/PlanBlockersSection.md"
    click n2 "../modules/PlanOwnerApprovals.md"
    click n3 "../modules/planningReturn.md"
    click n4 "../modules/usePlanningNavigationSummary.md"
    click n5 "../modules/useScopeLink.md"
    click n6 "../modules/iterationService.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanBlockersSection](../modules/PlanBlockersSection.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [planningReturn](../modules/planningReturn.md) |
| Outbound | [usePlanningNavigationSummary](../modules/usePlanningNavigationSummary.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanOwnerApprovals` | `({ iterationId }: { iterationId: number })` | — | The planned tasks of the iteration whose start waits for an owner's approval, as the readiness read lists them. |
