# PlanAgentDefinitionSection Module

**Path:** `frontend/src/components/planning/PlanAgentDefinitionSection.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/PlanAgentDefinitionSection.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/overview/overviewTaskThread` | `OVERVIEW_TASK_PARAM` | — | compiler-dependent |
| `../../features/planningMasters/planningTaskIssues` | `planningIssueTasksHref` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../types/iteration` | `AgentDefinitionBlocker` | Declaration | erased |
| `../tasks/taskStateChip` | `DefinitionField` | Declaration | erased |
| `../tasks/taskStateChip` | `TASK_FIELD_PARAM` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PlanAgentDefinitionSection` |
| Constants | `FIELD_BY_KEY`, `FIELD_LABEL_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanAgentDefinitionSection.tsx"]
    n1["frontend/src/components/tasks/DefinitionReasonsChip.test.tsx"]
    n2["frontend/src/components/tasks/taskStateChip.ts"]
    n3["frontend/src/features/overview/overviewTaskThread.ts"]
    n4["frontend/src/features/planningMasters/planningTaskIssues.ts"]
    n5["frontend/src/features/scope/useScopeLink.ts"]
    n6["frontend/src/pages/PlanPage.tsx"]
    n7["frontend/src/types/iteration.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n7
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n6 --> n0
    n6 --> n4
    n6 --> n5
    n6 --> n7
    click n0 "../modules/PlanAgentDefinitionSection.md"
    click n1 "../modules/DefinitionReasonsChip.test.md"
    click n2 "../modules/taskStateChip.md"
    click n3 "../modules/overviewTaskThread.md"
    click n4 "../modules/planningTaskIssues.md"
    click n5 "../modules/useScopeLink.md"
    click n6 "../modules/PlanPage.md"
    click n7 "../modules/types_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [DefinitionReasonsChip.test](../modules/DefinitionReasonsChip.test.md) |
| Inbound | [PlanPage](../modules/PlanPage.md) |
| Outbound | [taskStateChip](../modules/taskStateChip.md) |
| Outbound | [overviewTaskThread](../modules/overviewTaskThread.md) |
| Outbound | [planningTaskIssues](../modules/planningTaskIssues.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanAgentDefinitionSection` | <pre><code>&#40;&#123; iterationId&#44; count&#44; blockers &#125;&#58; &#123;&#10;    iterationId&#58; number&#59;&#10;    count&#58; number&#59;&#10;    blockers&#58; AgentDefinitionBlocker&#91;&#93;&#59;&#10;&#125;&#41;</code></pre> | — | Planned agent tasks that fail the agent definition check, as the server's planning readiness lists them: |
