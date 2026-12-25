# taskRowParts Module

**Path:** `frontend/src/components/tasks/taskRowParts.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/taskRowParts.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentDispatch` | `AgentDispatchState` | Declaration | erased |
| `../../features/agentDispatch` | `AGENT_DISPATCH_LABEL_KEY` | — | compiler-dependent |
| `../../features/deliveryState` | `DELIVERY_STATE_LABEL_KEY` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatEffortDays` | — | compiler-dependent |
| `./DefinitionReasonsChip` | `DefinitionReasonsChip` | — | compiler-dependent |
| `./taskStateChip` | `TaskStateChip` | Declaration | erased |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentDispatchLine`, `AssigneeKindIcon`, `EffortValue`, `TaskStateChipBadge` |
| Constants | `chipClassName`, `chipLabelKey` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/TemplateLabelSettings.test.tsx"]
    n1["frontend/src/components/tasks/DefinitionReasonsChip.test.tsx"]
    n2["frontend/src/components/tasks/DefinitionReasonsChip.tsx"]
    n3["frontend/src/components/tasks/KanbanBoard/KanbanCard.tsx"]
    n4["frontend/src/components/tasks/TaskReadView.tsx"]
    n5["frontend/src/components/tasks/TaskRow.tsx"]
    n6["frontend/src/components/tasks/taskRowParts.tsx"]
    n7["frontend/src/components/tasks/taskStateChip.ts"]
    n8["frontend/src/features/agentDispatch.ts"]
    n9["frontend/src/features/deliveryState.ts"]
    n10["frontend/src/utils/workNumbers.ts"]
    n0 --> n6
    n1 --> n6
    n1 --> n7
    n2 --> n7
    n3 --> n6
    n3 --> n7
    n4 --> n6
    n4 --> n10
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n9
    n8 --> n9
    click n0 "../modules/TemplateLabelSettings.test.md"
    click n1 "../modules/DefinitionReasonsChip.test.md"
    click n2 "../modules/DefinitionReasonsChip.md"
    click n3 "../modules/KanbanCard.md"
    click n4 "../modules/TaskReadView.md"
    click n5 "../modules/TaskRow.md"
    click n6 "../modules/taskRowParts.md"
    click n7 "../modules/taskStateChip.md"
    click n8 "../modules/agentDispatch.md"
    click n9 "../modules/deliveryState.md"
    click n10 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TemplateLabelSettings.test](../modules/TemplateLabelSettings.test.md) |
| Inbound | [DefinitionReasonsChip.test](../modules/DefinitionReasonsChip.test.md) |
| Inbound | [KanbanCard](../modules/KanbanCard.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Inbound | [TaskRow](../modules/TaskRow.md) |
| Outbound | [DefinitionReasonsChip](../modules/DefinitionReasonsChip.md) |
| Outbound | [taskStateChip](../modules/taskStateChip.md) |
| Outbound | [agentDispatch](../modules/agentDispatch.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskStateChipBadge` | `({ chip, className, wraps = false }: { chip: TaskStateChip; className?: string; wraps?: boolean })` | — | The one state chip of a task; `className` adds visibility rules such as hiding it on narrow rows. |
| `AssigneeKindIcon` | `({ kind, className }: { kind?: 'human' \| 'agent' \| 'hybrid'; className?: string })` | — | A person or an agent, told apart by icon. |
| `AgentDispatchLine` | `({ dispatch, className }: { dispatch: AgentDispatchState; className?: string })` | — | The agent status line under an agent's name. |
| `EffortValue` | `({ effort, className }: { effort: number \| null; className?: string })` | — | Days of effort; `null` shows an unknown estimate as a dash that a screen reader names. |
