# useAgentAccess Module

**Path:** `frontend/src/hooks/useAgentAccess.ts`

## Description

_Auto-generated from `frontend/src/hooks/useAgentAccess.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/agentAccess` | `AGENT_API_KEY_CHANGED_EVENT`, `hasAgentApiKey` | — | compiler-dependent |
| `react` | `useEffect`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useAgentAccess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n1["frontend/src/components/settings/AgentAccessPanel.tsx"]
    n2["frontend/src/components/tasks/PipelineTaskEvidence.tsx"]
    n3["frontend/src/components/tasks/usePipeline.ts"]
    n4["frontend/src/components/tasks/usePipelineBoard.ts"]
    n5["frontend/src/components/team/AgentModelAdministration.tsx"]
    n6["frontend/src/components/team/ModelCardsView.tsx"]
    n7["frontend/src/components/team/TeamDirectory.tsx"]
    n8["frontend/src/hooks/useAgentAccess.ts"]
    n9["frontend/src/pages/TasksPage.tsx"]
    n10["frontend/src/utils/agentAccess.ts"]
    n0 --> n8
    n1 --> n8
    n1 --> n10
    n2 --> n0
    n2 --> n8
    n3 --> n8
    n4 --> n8
    n5 --> n8
    n6 --> n8
    n7 --> n8
    n8 --> n10
    n9 --> n2
    n9 --> n4
    n9 --> n8
    click n0 "../modules/TaskRoutingPanel.md"
    click n1 "../modules/AgentAccessPanel.md"
    click n2 "../modules/PipelineTaskEvidence.md"
    click n3 "../modules/usePipeline.md"
    click n4 "../modules/usePipelineBoard.md"
    click n5 "../modules/AgentModelAdministration.md"
    click n6 "../modules/ModelCardsView.md"
    click n7 "../modules/TeamDirectory.md"
    click n8 "../modules/useAgentAccess.md"
    click n9 "../modules/TasksPage.md"
    click n10 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Inbound | [AgentAccessPanel](../modules/AgentAccessPanel.md) |
| Inbound | [PipelineTaskEvidence](../modules/PipelineTaskEvidence.md) |
| Inbound | [usePipeline](../modules/usePipeline.md) |
| Inbound | [usePipelineBoard](../modules/usePipelineBoard.md) |
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ModelCardsView](../modules/ModelCardsView.md) |
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [agentAccess](../modules/agentAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAgentAccess` | `()` | — | — |
