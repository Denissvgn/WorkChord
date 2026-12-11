# usePipelineBoard Module

**Path:** `frontend/src/components/tasks/usePipelineBoard.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/usePipelineBoard.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/scope/workScope` | `ScopeIteration`, `ScopeProject` | Declaration | erased |
| `../../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentPipelineColumn`, `AgentPipelinePage` | Specifier | compiler-dependent |
| `../../types/agent` | `PIPELINE_COLUMNS` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/graphLimitError` | `isGraphLimitError` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `./TaskFiltersBar` | `TaskFilters` | Declaration | erased |
| `@tanstack/react-query` | `InfiniteData` | Specifier | compiler-dependent |
| `@tanstack/react-query` | `useInfiniteQuery`, `useQueryClient` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `usePipelineBoard` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/usePipelineBoard.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/usePipelineBoard.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [PagePosition](../entities/PagePosition.md) | Type alias | 12 | `{ stage?: AgentPipelineColumn; cursor?: string }` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `usePipelineBoard` | <pre><code>&#40;enabled&#58; boolean&#44; &#123;&#10;    project&#44; iteration&#44; stage&#44; search&#44; agent&#44; filters&#44;&#10;&#125;&#58; &#123;&#10;    project&#58; ScopeProject &#124; undefined&#59;&#10;    iteration&#58; ScopeIteration &#124; undefined&#59;&#10;    stage&#58; string &#124; null&#59;&#10;    search&#58; string&#59;&#10;    agent&#58; string&#59;&#10;    filters&#58; TaskFilters&#59;&#10;&#125;&#41;</code></pre> | — | — |
