# usePipeline Module

**Path:** `frontend/src/components/tasks/usePipeline.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/usePipeline.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/scope/workScope` | `ScopeIteration`, `ScopeProject` | Declaration | erased |
| `../../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/graphLimitError` | `isGraphLimitError` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `usePipeline` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/usePipeline.ts"]
    n1["frontend/src/features/scope/workScope.ts"]
    n2["frontend/src/hooks/useAdminAccess.ts"]
    n3["frontend/src/hooks/useAgentAccess.ts"]
    n4["frontend/src/pages/OverviewPage.tsx"]
    n5["frontend/src/services/agentService.ts"]
    n6["frontend/src/utils/apiError.ts"]
    n7["frontend/src/utils/graphLimitError.ts"]
    n8["frontend/src/utils/protectedQueries.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n6
    n8 --> n6
    click n0 "../modules/usePipeline.md"
    click n1 "../modules/workScope.md"
    click n2 "../modules/useAdminAccess.md"
    click n3 "../modules/useAgentAccess.md"
    click n4 "../modules/OverviewPage.md"
    click n5 "../modules/agentService.md"
    click n6 "../modules/apiError.md"
    click n7 "../modules/graphLimitError.md"
    click n8 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OverviewPage](../modules/OverviewPage.md) |
| Outbound | [workScope](../modules/workScope.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [useAgentAccess](../modules/useAgentAccess.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [graphLimitError](../modules/graphLimitError.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `usePipeline` | `(project: ScopeProject \| undefined, iteration: ScopeIteration \| undefined, reviewIterations: ScopeIteration[])` | — | — |
