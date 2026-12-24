# deliveryState.test Module

**Path:** `frontend/src/features/deliveryState.test.ts`

## Description

_Auto-generated from `frontend/src/features/deliveryState.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/tasks/taskStateChip` | `taskStateChip` | — | compiler-dependent |
| `../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../types/task` | `Task` | Declaration | erased |
| `./agentDispatch` | `taskAgentDispatchState` | — | compiler-dependent |
| `./agentTeamSetup/waitingWork` | `waitingStep`, `mayWaitForAgent` | — | compiler-dependent |
| `./deliveryState` | `DeliveryFacts` | Declaration | erased |
| `./deliveryState` | `deliveryStateOf` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `NOW`, `LATER`, `EARLIER`, `retained`, `RUNTIMES` |
| Module calls | `NOW = parse`, `describe.each(RUNTIMES)`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/taskStateChip.ts"]
    n1["frontend/src/features/agentDispatch.ts"]
    n2["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n3["frontend/src/features/deliveryState.test.ts"]
    n4["frontend/src/features/deliveryState.ts"]
    n5["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n6["frontend/src/types/task.ts"]
    n0 --> n4
    n0 --> n6
    n1 --> n4
    n1 --> n6
    n2 --> n4
    n2 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n6
    n5 --> n6
    click n0 "../modules/taskStateChip.md"
    click n1 "../modules/agentDispatch.md"
    click n2 "../modules/agentTeamSetup_waitingWork.md"
    click n3 "../modules/deliveryState.test.md"
    click n4 "../modules/deliveryState.md"
    click n5 "../modules/deliveryEvidence.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [taskStateChip](../modules/taskStateChip.md) |
| Outbound | [agentDispatch](../modules/agentDispatch.md) |
| Outbound | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
