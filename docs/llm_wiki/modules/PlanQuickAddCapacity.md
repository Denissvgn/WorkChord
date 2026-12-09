# PlanQuickAddCapacity Module

**Path:** `frontend/src/components/capacity/PlanQuickAddCapacity.tsx`

## Description

The capacity picker loads profiles when it opens and excludes profiles already assigned to the selected iteration. A planner can select several people or agents before confirming. It refreshes the relevant iteration and planning data after the membership update.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/iteration` | `Iteration` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `./capacityMutations` | `addCapacityRows`, `refreshCapacity` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PlanQuickAddCapacity` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/capacityMutations.ts"]
    n1["frontend/src/components/capacity/CapacitySection.tsx"]
    n2["frontend/src/components/capacity/PlanQuickAddCapacity.test.tsx"]
    n3["frontend/src/components/capacity/PlanQuickAddCapacity.tsx"]
    n4["frontend/src/components/common/Button.tsx"]
    n5["frontend/src/components/common/DisabledControl.tsx"]
    n6["frontend/src/components/common/Modal.tsx"]
    n7["frontend/src/components/feedback/QueryState.tsx"]
    n8["frontend/src/services/teamService.ts"]
    n9["frontend/src/types/iteration.ts"]
    n10["frontend/src/types/team.ts"]
    n11["frontend/src/utils/apiError.ts"]
    n0 --> n8
    n0 --> n10
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n1 --> n11
    n2 --> n3
    n2 --> n9
    n2 --> n10
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n7 --> n4
    n7 --> n11
    n8 --> n10
    click n0 "../modules/capacityMutations.md"
    click n1 "../modules/CapacitySection.md"
    click n2 "../modules/PlanQuickAddCapacity.test.md"
    click n3 "../modules/PlanQuickAddCapacity.md"
    click n4 "../modules/Button.md"
    click n5 "../modules/DisabledControl.md"
    click n6 "../modules/Modal.md"
    click n7 "../modules/QueryState.md"
    click n8 "../modules/teamService.md"
    click n9 "../modules/types_iteration.md"
    click n10 "../modules/types_team.md"
    click n11 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Inbound | [PlanQuickAddCapacity.test](../modules/PlanQuickAddCapacity.test.md) |
| Outbound | [capacityMutations](../modules/capacityMutations.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanQuickAddCapacity` | <pre><code>&#40;&#123; iteration&#44; members&#44; primary &#61; true&#44; disabledReason &#125;&#58; &#123;&#10;    iteration&#58; Iteration&#59; members&#58; TeamMember&#91;&#93;&#59; primary&#63;&#58; boolean&#59; disabledReason&#63;&#58; string &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | Adds one capacity row from an existing profile without leaving the plan (the default case). |
