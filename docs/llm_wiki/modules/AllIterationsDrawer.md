# AllIterationsDrawer Module

**Path:** `frontend/src/components/iteration/AllIterationsDrawer.tsx`

## Description

_Auto-generated from `frontend/src/components/iteration/AllIterationsDrawer.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../types/iteration` | `Iteration` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../ui` | `SlideOverDrawer` | — | compiler-dependent |
| `./IterationImportDialog` | `IterationImportDialog` | — | compiler-dependent |
| `./IterationList` | `IterationList` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `Upload` | — | compiler-dependent |
| `react` | `ChangeEvent` | Declaration | erased |
| `react` | `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AllIterationsDrawer` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/iteration/AllIterationsDrawer.test.tsx"]
    n3["frontend/src/components/iteration/AllIterationsDrawer.tsx"]
    n4["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n5["frontend/src/components/iteration/IterationList.tsx"]
    n6["frontend/src/components/planning/PlanIterationDrawers.tsx"]
    n7["frontend/src/components/ui/index.ts"]
    n8["frontend/src/features/identity/useReadOnly.ts"]
    n9["frontend/src/services/projectService.ts"]
    n10["frontend/src/types/iteration.ts"]
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n0
    n5 --> n0
    n5 --> n1
    n5 --> n10
    n6 --> n3
    n6 --> n8
    n6 --> n10
    n9 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/AllIterationsDrawer.test.md"
    click n3 "../modules/AllIterationsDrawer.md"
    click n4 "../modules/IterationImportDialog.md"
    click n5 "../modules/IterationList.md"
    click n6 "../modules/PlanIterationDrawers.md"
    click n7 "../modules/index.md"
    click n8 "../modules/useReadOnly.md"
    click n9 "../modules/projectService.md"
    click n10 "../modules/types_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AllIterationsDrawer.test](../modules/AllIterationsDrawer.test.md) |
| Inbound | [PlanIterationDrawers](../modules/PlanIterationDrawers.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [IterationImportDialog](../modules/IterationImportDialog.md) |
| Outbound | [IterationList](../modules/IterationList.md) |
| Outbound | [index](../modules/index.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [projectService](../modules/projectService.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AllIterationsDrawerProps](../entities/AllIterationsDrawerProps.md) | Interface | 15 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AllIterationsDrawer` | `({ projectId, onOpen, onEdit, onClose }: AllIterationsDrawerProps)` | — | Every iteration of the project in scope, with Open, Edit, Export and Delete per row and Import in the header. |
