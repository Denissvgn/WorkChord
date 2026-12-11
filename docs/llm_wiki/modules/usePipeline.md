# usePipeline Module

**Path:** `frontend/src/components/tasks/usePipeline.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/usePipeline.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentPipeline` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/graphLimitError` | `isGraphLimitError` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useMemo` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `usePipeline` |
| Constants | `EMPTY_PIPELINE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/usePipeline.ts"]
    n1["frontend/src/hooks/useAdminAccess.ts"]
    n2["frontend/src/hooks/useAgentAccess.ts"]
    n3["frontend/src/pages/OverviewPage.tsx"]
    n4["frontend/src/services/agentService.ts"]
    n5["frontend/src/types/agent.ts"]
    n6["frontend/src/utils/apiError.ts"]
    n7["frontend/src/utils/graphLimitError.ts"]
    n8["frontend/src/utils/protectedQueries.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n3 --> n0
    n3 --> n6
    n4 --> n5
    n8 --> n6
    click n0 "../modules/usePipeline.md"
    click n1 "../modules/useAdminAccess.md"
    click n2 "../modules/useAgentAccess.md"
    click n3 "../modules/OverviewPage.md"
    click n4 "../modules/agentService.md"
    click n5 "../modules/types_agent.md"
    click n6 "../modules/apiError.md"
    click n7 "../modules/graphLimitError.md"
    click n8 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OverviewPage](../modules/OverviewPage.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [useAgentAccess](../modules/useAgentAccess.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [graphLimitError](../modules/graphLimitError.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `usePipeline` | `(enabled: boolean)` | — | — |
