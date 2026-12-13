# PlanQuickAddCapacity Module

**Path:** `frontend/src/components/capacity/PlanQuickAddCapacity.tsx`

## Description

The capacity picker loads profiles when it opens and excludes profiles already assigned to the selected iteration. A planner can select several people or agents before confirming. It refreshes the relevant iteration and planning data after the membership update.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `actorRefKey` | — | compiler-dependent |
| `../../types/iteration` | `Iteration` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `./StaffingRoster` | `StaffingRosterStatus` | — | compiler-dependent |
| `./capacityMutations` | `addCapacityRows`, `refreshCapacity` | — | compiler-dependent |
| `./useStaffingRoster` | `useStaffingRoster` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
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
    n0["frontend"]
    n1["frontend/src/components/capacity/PlanQuickAddCapacity.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/PlanQuickAddCapacity.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (2) |
| Outbound | `frontend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanQuickAddCapacity` | <pre><code>&#40;&#123; iteration&#44; members&#44; primary &#61; true&#44; disabledReason &#125;&#58; &#123;&#10;    iteration&#58; Iteration&#59; members&#58; TeamMember&#91;&#93;&#59; primary&#63;&#58; boolean&#59; disabledReason&#63;&#58; string &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | Adds one capacity row from an existing profile without leaving the plan (the default case). |
