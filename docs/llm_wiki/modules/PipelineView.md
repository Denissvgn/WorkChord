# PipelineView Module

**Path:** `frontend/src/components/tasks/PipelineView.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/PipelineView.tsx`._

When the selected stage contains a visible held rework task, the stage explains that execution needs intervention. A held task identifies the PM as accountable and shows the actor ID when recorded. Handoff reasons take precedence over readiness blockers, with translations for known codes and the raw code shown otherwise.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/firstRun/NextStepEmptyState` | `NextStepEmptyState` | — | compiler-dependent |
| `../../features/firstRun/firstRunSteps` | `firstRunPlanHref` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../navigation/useCurrentAddress` | `useChangeSearchParams` | — | compiler-dependent |
| `../../types/agent` | `PIPELINE_COLUMNS` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/graphLimitError` | `isGraphLimitError` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatEffortDays` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState`, `QueryStaleState` | — | compiler-dependent |
| `../settings/AdminAccessGate` | `AdminAccessGate` | — | compiler-dependent |
| `../ui/InlineEmptyState` | `InlineEmptyState` | — | compiler-dependent |
| `../ui/tone` | `priorityChipClassName` | — | compiler-dependent |
| `./PipelineMergeHold` | `PipelineMergeHold` | — | compiler-dependent |
| `./TaskAssigneeDisplay` | `TaskAssigneeDisplay` | — | compiler-dependent |
| `./usePipelineBoard` | `usePipelineBoard` | Declaration | erased |
| `./useTaskDeliveryFacts` | `useListedDelivery` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Calendar`, `Folder` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PipelineView` |
| Constants | `HUMAN_GATED_STAGES`, `STAGE_ACTION_KEYS` |
| Module calls | `HUMAN_GATED_STAGES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/PipelineView.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/PipelineView.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (6) |
| Outbound | `frontend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PipelineView` | <pre><code>&#40;&#123; query&#44; onOpenTask&#44; hasActiveFilters &#61; false&#44; onClearFilters &#125;&#58; &#123;&#10;    query&#58; ReturnType&#60;typeof usePipelineBoard&#62;&#59;&#10;    onOpenTask&#58; &#40;task&#58; Task&#41; &#61;&#62; void&#59;&#10;    hasActiveFilters&#63;&#58; boolean&#59;&#10;    onClearFilters&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
