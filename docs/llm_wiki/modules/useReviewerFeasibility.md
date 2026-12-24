# useReviewerFeasibility Module

**Path:** `frontend/src/components/agent/useReviewerFeasibility.ts`

## Description

_Auto-generated from `frontend/src/components/agent/useReviewerFeasibility.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentCapabilities`, `AgentRoutingCandidate`, `ReviewerFeasibility`, `ReviewerFeasibilityRequest`, `TaskRoutingAssessment` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useReviewerFeasibility` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/agent/ReviewerFeasibilityPanel.tsx"]
    n1["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n2["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n3["frontend/src/services/agentService.ts"]
    n4["frontend/src/types/agent.ts"]
    n5["frontend/src/types/task.ts"]
    n6["frontend/src/utils/protectedQueries.ts"]
    n0 --> n2
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n3 --> n4
    n4 --> n5
    click n0 "../modules/ReviewerFeasibilityPanel.md"
    click n1 "../modules/TaskRoutingPanel.md"
    click n2 "../modules/useReviewerFeasibility.md"
    click n3 "../modules/agentService.md"
    click n4 "../modules/types_agent.md"
    click n5 "../modules/types_task.md"
    click n6 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ReviewerFeasibilityPanel](../modules/ReviewerFeasibilityPanel.md) |
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Proposal](../entities/Proposal.md) | Interface | 11 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useReviewerFeasibility` | `({ task, execution, capabilities, roster, assessment, onChange }: Proposal)` | — | This comparison never substitutes for an execution preview or the eventual artifact review. |
