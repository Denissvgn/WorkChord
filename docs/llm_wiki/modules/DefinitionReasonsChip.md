# DefinitionReasonsChip Module

**Path:** `frontend/src/components/tasks/DefinitionReasonsChip.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/DefinitionReasonsChip.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/overview/overviewTaskThread` | `OVERVIEW_TASK_PARAM` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./taskStateChip` | `DefinitionField`, `DefinitionReason` | Declaration | erased |
| `./taskStateChip` | `TASK_FIELD_PARAM` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `react` | `useEffect`, `useId`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DefinitionReasonsChip` |
| Constants | `FIX_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/tasks/DefinitionReasonsChip.tsx"]
    n2["frontend/src/components/tasks/taskRowParts.tsx"]
    n3["frontend/src/components/tasks/taskStateChip.ts"]
    n4["frontend/src/features/overview/overviewTaskThread.ts"]
    n5["frontend/src/features/scope/useScopeLink.ts"]
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n1
    n2 --> n3
    click n0 "../modules/Button.md"
    click n1 "../modules/DefinitionReasonsChip.md"
    click n2 "../modules/taskRowParts.md"
    click n3 "../modules/taskStateChip.md"
    click n4 "../modules/overviewTaskThread.md"
    click n5 "../modules/useScopeLink.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [taskRowParts](../modules/taskRowParts.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [taskStateChip](../modules/taskStateChip.md) |
| Outbound | [overviewTaskThread](../modules/overviewTaskThread.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `DefinitionReasonsChip` | `({ taskId, reasons, className }: { taskId: number; reasons: DefinitionReason[]; className?: string })` | — | The Needs definition chip. It opens a short list of what the task's own readiness says is missing, |
