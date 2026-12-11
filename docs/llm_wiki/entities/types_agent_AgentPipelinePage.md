# AgentPipelinePage

**Location:** `frontend/src/types/agent.ts:862`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentPipelinePage` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `stage` | `AgentPipelineColumn` | Yes | — | — |
| `items` | `AgentPipelineTask[]` | Yes | — | — |
| `next_cursor` | `string \| null` | Yes | — | — |
| `counts` | `Record<AgentPipelineColumn, number>` | Yes | — | — |
| `agents` | `string[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelinePage (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/tasks/usePipelineBoard.ts"]
    n2["frontend/src/pages/OverviewPage.test.tsx"]
    n3["frontend/src/pages/TasksPage.pipeline.test.tsx"]
    n4["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/usePipelineBoard.md"
    click n2 "../modules/OverviewPage.test.md"
    click n3 "../modules/TasksPage.pipeline.test.md"
    click n4 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `agents`, `counts`, `items`, `next_cursor`, `stage` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `usePipelineBoard` | import | [usePipelineBoard](../modules/usePipelineBoard.md) | — |
| `OverviewPage.test` | import | [OverviewPage.test](../modules/OverviewPage.test.md) | — |
| `TasksPage.pipeline.test` | import | [TasksPage.pipeline.test](../modules/TasksPage.pipeline.test.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
