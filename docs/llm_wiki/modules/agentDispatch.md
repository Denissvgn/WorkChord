# agentDispatch Module

**Path:** `frontend/src/features/agentDispatch.ts`

## Description

_Auto-generated from `frontend/src/features/agentDispatch.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/task` | `Task`, `TaskStatus` | Declaration | erased |
| `../utils/taskState` | `isEndedState`, `stateOf` | — | compiler-dependent |
| `./deliveryState` | `DeliveryFacts`, `DeliveryState` | Declaration | erased |
| `./deliveryState` | `deliveryStateOf`, `DELIVERY_STATE_LABEL_KEY`, `hasLiveClaim` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_DISPATCH_LABEL_KEY`, `AgentDispatchFacts`, `AgentDispatchState`, `agentDispatchState`, `taskAgentDispatchState` |
| Constants | `AGENT_DISPATCH_LABEL_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskAssigneeDisplay.tsx"]
    n1["frontend/src/components/tasks/TaskRow.tsx"]
    n2["frontend/src/components/tasks/taskRowParts.tsx"]
    n3["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n4["frontend/src/features/agentDispatch.test.ts"]
    n5["frontend/src/features/agentDispatch.ts"]
    n6["frontend/src/features/deliveryState.test.ts"]
    n7["frontend/src/features/deliveryState.ts"]
    n8["frontend/src/types/task.ts"]
    n9["frontend/src/utils/taskState.ts"]
    n0 --> n5
    n0 --> n8
    n1 --> n2
    n1 --> n5
    n1 --> n8
    n1 --> n9
    n2 --> n5
    n2 --> n7
    n3 --> n1
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n4 --> n5
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n8
    n7 --> n9
    n9 --> n8
    click n0 "../modules/TaskAssigneeDisplay.md"
    click n1 "../modules/TaskRow.md"
    click n2 "../modules/taskRowParts.md"
    click n3 "../modules/useAgentRowFacts.md"
    click n4 "../modules/agentDispatch.test.md"
    click n5 "../modules/agentDispatch.md"
    click n6 "../modules/deliveryState.test.md"
    click n7 "../modules/deliveryState.md"
    click n8 "../modules/types_task.md"
    click n9 "../modules/taskState.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskAssigneeDisplay](../modules/TaskAssigneeDisplay.md) |
| Inbound | [TaskRow](../modules/TaskRow.md) |
| Inbound | [taskRowParts](../modules/taskRowParts.md) |
| Inbound | [useAgentRowFacts](../modules/useAgentRowFacts.md) |
| Inbound | [agentDispatch.test](../modules/agentDispatch.test.md) |
| Inbound | [deliveryState.test](../modules/deliveryState.test.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [taskState](../modules/taskState.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentDispatchFacts](../entities/AgentDispatchFacts.md) | Interface | 13 | — | — |
| [AgentDispatchState](../entities/AgentDispatchState.md) | Type alias | 10 | <pre><code>&#39;noAgentConnected&#39; &#124; &#39;notSentYet&#39; &#124; &#39;queued&#39; &#124; &#39;working&#39; &#124; &#39;claimExpired&#39; &#124; &#39;submitted&#39; &#124; &#39;waitingForReview&#39;&#10;    &#124; &#39;inReview&#39; &#124; &#39;acceptedAwaitingMerge&#39; &#124; &#39;retained&#39; &#124; &#39;estimateCurrent&#39; &#124; &#39;estimateStale&#39; &#124; &#39;estimateMissing&#39; &#124; &#39;unknown&#39;</code></pre> | Where an agent's work on a task stands, as one line under the agent's name. `unknown` is the |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `agentDispatchState` | `({ status, liveAssignment, runBegun, claimExpired, delivery, agentConnected, retained, estimateState }: AgentDispatchFacts) -> AgentDispatchState \| null` | — | The dispatch state of a task given to an agent, from fields the task and team APIs return. |
| `taskAgentDispatchState` | `(task: DeliveryFacts, agentConnected: boolean \| undefined) -> AgentDispatchState \| null` | — | The dispatch facts a loaded task carries; whether the agent is connected comes from the team read. |
