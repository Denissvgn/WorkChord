# useCurrentAddress Module

**Path:** `frontend/src/navigation/useCurrentAddress.ts`

## Description

_Auto-generated from `frontend/src/navigation/useCurrentAddress.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `useCallback`, `useContext`, `useMemo` | — | compiler-dependent |
| `react-router-dom` | `Location`, `NavigateOptions` | Specifier | compiler-dependent |
| `react-router-dom` | `UNSAFE_DataRouterContext`, `UNSAFE_NavigationContext`, `useHref`, `useLocation`, `useNavigate` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useChangeSearchParams`, `usePageAddress` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/PagedTaskBrowser.tsx"]
    n1["frontend/src/components/tasks/PipelineView.tsx"]
    n2["frontend/src/components/tasks/TaskEditorDrawer.tsx"]
    n3["frontend/src/components/tasks/TaskList.tsx"]
    n4["frontend/src/components/tasks/TaskReadView.tsx"]
    n5["frontend/src/features/scope/useScopeLink.ts"]
    n6["frontend/src/features/scope/useWorkScope.ts"]
    n7["frontend/src/navigation/useCurrentAddress.ts"]
    n8["frontend/src/pages/TasksPage.tsx"]
    n0 --> n7
    n1 --> n5
    n1 --> n7
    n2 --> n4
    n2 --> n5
    n2 --> n7
    n3 --> n0
    n3 --> n5
    n3 --> n7
    n4 --> n5
    n4 --> n7
    n5 --> n7
    n6 --> n7
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    click n0 "../modules/PagedTaskBrowser.md"
    click n1 "../modules/PipelineView.md"
    click n2 "../modules/TaskEditorDrawer.md"
    click n3 "../modules/TaskList.md"
    click n4 "../modules/TaskReadView.md"
    click n5 "../modules/useScopeLink.md"
    click n6 "../modules/useWorkScope.md"
    click n7 "../modules/useCurrentAddress.md"
    click n8 "../modules/TasksPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PagedTaskBrowser](../modules/PagedTaskBrowser.md) |
| Inbound | [PipelineView](../modules/PipelineView.md) |
| Inbound | [TaskEditorDrawer](../modules/TaskEditorDrawer.md) |
| Inbound | [TaskList](../modules/TaskList.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Inbound | [useScopeLink](../modules/useScopeLink.md) |
| Inbound | [useWorkScope](../modules/useWorkScope.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `usePageAddress` | `()` | — | The address of the page this component is shown on. The router shows a new address in a transition, so |
| `useChangeSearchParams` | `()` | — | Changes parameters of the current page's address. `change` gets the parameters the address has at |
