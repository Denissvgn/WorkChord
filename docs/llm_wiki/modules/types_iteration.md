# iteration Module

**Path:** `frontend/src/types/iteration.ts`

## Description

_Auto-generated from `frontend/src/types/iteration.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./quota` | `QuotaUtilization`, `SupplierQuotaIssue` | Declaration | erased |
| `./task` | `OwnerApprovalWait`, `TaskDisplayedState` | Declaration | erased |
| `./workMetrics` | `WorkMetrics` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentDefinitionBlocker`, `Iteration`, `IterationClosure`, `IterationCreate`, `IterationPlanningReadinessSummary`, `IterationProject`, `IterationSeriesCreate`, `IterationSeriesResponse`, `IterationSeriesStop`, `IterationSummary`, `IterationUpdate`, `PlanCheckpoint`, `QuotaReview`, `ReleasedHoursRow`, `UndispatchableAgentRow`, `UndispatchableReason` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/types/iteration.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/types_iteration.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (56) |
| Outbound | `frontend` (3) |

> All 59 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [IterationProject](../entities/IterationProject.md) | Interface | 4 | — | — |
| [Iteration](../entities/types_iteration_Iteration.md) | Interface | 11 | — | — |
| [IterationCreate](../entities/types_iteration_IterationCreate.md) | Interface | 28 | — | — |
| [IterationUpdate](../entities/types_iteration_IterationUpdate.md) | Interface | 38 | — | — |
| [IterationSeriesCreate](../entities/types_iteration_IterationSeriesCreate.md) | Interface | 52 | — | — |
| [IterationSeriesResponse](../entities/types_iteration_IterationSeriesResponse.md) | Interface | 63 | — | — |
| [IterationSummary](../entities/types_iteration_IterationSummary.md) | Interface | 67 | `WorkMetrics` | — |
| [AgentDefinitionBlocker](../entities/types_iteration_AgentDefinitionBlocker.md) | Interface | 91 | — | — |
| [IterationClosure](../entities/types_iteration_IterationClosure.md) | Interface | 97 | — | — |
| [ReleasedHoursRow](../entities/types_iteration_ReleasedHoursRow.md) | Interface | 107 | — | — |
| [QuotaReview](../entities/types_iteration_QuotaReview.md) | Interface | 114 | — | — |
| [IterationPlanningReadinessSummary](../entities/types_iteration_IterationPlanningReadinessSummary.md) | Interface | 123 | — | — |
| [UndispatchableAgentRow](../entities/types_iteration_UndispatchableAgentRow.md) | Interface | 176 | — | — |
| [PlanCheckpoint](../entities/types_iteration_PlanCheckpoint.md) | Interface | 186 | — | — |
| [IterationSeriesStop](../entities/types_iteration_IterationSeriesStop.md) | Type alias | 48 | <pre><code>&#124; &#123; mode&#58; &#39;count&#39;&#59; count&#58; number &#125;&#10;    &#124; &#123; mode&#58; &#39;until&#95;date&#39;&#59; until&#95;date&#58; string &#125;</code></pre> | — |
| [UndispatchableReason](../entities/UndispatchableReason.md) | Type alias | 172 | <pre><code>&#124; &#39;no&#95;agent&#39; &#124; &#39;agent&#95;disabled&#39; &#124; &#39;agent&#95;not&#95;active&#39; &#124; &#39;agent&#95;not&#95;authorized&#39;&#10;    &#124; &#39;agent&#95;team&#95;disabled&#39; &#124; &#39;agent&#95;outside&#95;team&#39; &#124; &#39;no&#95;model&#95;binding&#39;</code></pre> | — |
