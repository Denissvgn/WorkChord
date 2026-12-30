# scopeParams Module

**Path:** `frontend/src/navigation/scopeParams.ts`

## Description

_Auto-generated from `frontend/src/navigation/scopeParams.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `formatScope`, `parseScope` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskEditorDrawer.tsx"]
    n1["frontend/src/features/firstRun/SampleProjectAction.tsx"]
    n2["frontend/src/features/scope/namedIteration.ts"]
    n3["frontend/src/features/scope/useScopeLink.ts"]
    n4["frontend/src/features/scope/useWorkScope.ts"]
    n5["frontend/src/features/scope/workScope.ts"]
    n6["frontend/src/navigation/scopeParams.check.test.ts"]
    n7["frontend/src/navigation/scopeParams.ts"]
    n8["frontend/src/pages/TasksPage.tsx"]
    n9["frontend/src/store/iterationStore.ts"]
    n0 --> n3
    n0 --> n7
    n1 --> n4
    n1 --> n5
    n1 --> n7
    n2 --> n7
    n3 --> n5
    n3 --> n7
    n4 --> n2
    n4 --> n5
    n4 --> n7
    n5 --> n7
    n6 --> n7
    n8 --> n0
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n9 --> n5
    n9 --> n7
    click n0 "../modules/TaskEditorDrawer.md"
    click n1 "../modules/SampleProjectAction.md"
    click n2 "../modules/namedIteration.md"
    click n3 "../modules/useScopeLink.md"
    click n4 "../modules/useWorkScope.md"
    click n5 "../modules/workScope.md"
    click n6 "../modules/scopeParams.check.test.md"
    click n7 "../modules/scopeParams.md"
    click n8 "../modules/TasksPage.md"
    click n9 "../modules/iterationStore.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskEditorDrawer](../modules/TaskEditorDrawer.md) |
| Inbound | [SampleProjectAction](../modules/SampleProjectAction.md) |
| Inbound | [namedIteration](../modules/namedIteration.md) |
| Inbound | [useScopeLink](../modules/useScopeLink.md) |
| Inbound | [useWorkScope](../modules/useWorkScope.md) |
| Inbound | [workScope](../modules/workScope.md) |
| Inbound | [scopeParams.check.test](../modules/scopeParams.check.test.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |
| Inbound | [iterationStore](../modules/iterationStore.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Scope](../entities/scopeParams_Scope.md) | Type alias | 1 | `{ project: number \| 'all'; iteration: number \| 'backlog' }` | — |
| [ParsedScope](../entities/scopeParams_ParsedScope.md) | Type alias | 2 | `Partial<Scope>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `parseScope` | `(search: string) -> ParsedScope` | — | — |
| `formatScope` | `(scope: Scope, search: string) -> string` | — | — |
