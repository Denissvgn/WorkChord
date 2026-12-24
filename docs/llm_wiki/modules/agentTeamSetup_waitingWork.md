# waitingWork Module

**Path:** `frontend/src/features/agentTeamSetup/waitingWork.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/waitingWork.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentActorRosterItem`, `AgentAssignmentReadItem`, `AgentTeamMemberStatus`, `AgentTeamRole`, `AgentTeamStatus` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/taskState` | `isEndedState`, `stateOf` | — | compiler-dependent |
| `../deliveryState` | `deliveryStateOf`, `reviewUnknown` | — | compiler-dependent |
| `./connectAgent` | `AgentRuntime`, `MemberConnectionState` | Specifier | compiler-dependent |
| `./connectAgent` | `memberConnection`, `runtimeOfReference` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `Candidate`, `OwnAssignment`, `RoleWait`, `RuntimeState`, `TeamRead`, `WaitingPlan`, `WaitingSources`, `WaitingStep`, `bestState`, `liveAssignment`, `mayWaitForAgent`, `runtimeState`, `waitingRoles`, `waitingStep` |
| Constants | `RANK`, `ASSIGNMENT_MODE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/useWaitingWork.ts"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n2["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n3["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n4["frontend/src/features/deliveryState.test.ts"]
    n5["frontend/src/features/deliveryState.ts"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/types/task.ts"]
    n8["frontend/src/utils/taskState.ts"]
    n0 --> n3
    n0 --> n7
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n4 --> n3
    n4 --> n5
    n4 --> n7
    n5 --> n7
    n5 --> n8
    n6 --> n7
    n8 --> n7
    click n0 "../modules/useWaitingWork.md"
    click n1 "../modules/WaitingWorkNotice.md"
    click n2 "../modules/connectAgent.md"
    click n3 "../modules/agentTeamSetup_waitingWork.md"
    click n4 "../modules/deliveryState.test.md"
    click n5 "../modules/deliveryState.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/types_task.md"
    click n8 "../modules/taskState.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useWaitingWork](../modules/useWaitingWork.md) |
| Inbound | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) |
| Inbound | [deliveryState.test](../modules/deliveryState.test.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [taskState](../modules/taskState.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TeamRead](../entities/TeamRead.md) | Interface | 85 | — | — |
| [WaitingSources](../entities/WaitingSources.md) | Interface | 87 | — | — |
| [Candidate](../entities/agentTeamSetup_waitingWork_Candidate.md) | Interface | 95 | — | — |
| [RoleWait](../entities/RoleWait.md) | Interface | 108 | — | — |
| [WaitingPlan](../entities/WaitingPlan.md) | Interface | 172 | — | — |
| [WaitingStep](../entities/WaitingStep.md) | Type alias | 12 | `'dispatch' \| 'execution' \| 'review' \| 'reviewRouting' \| 'unread' \| 'reviewUnread'` | What open agent work is waiting for: to be sent, to be begun, to be reviewed, or to be given to a |
| [RuntimeState](../entities/RuntimeState.md) | Type alias | 18 | `'connected' \| 'busy' \| 'unknown' \| 'stale' \| 'unseen' \| 'unacknowledged' \| 'notReady' \| 'unsupported' \| 'setup' \| 'missing'` | Whether one agent can take the step, as far as the reads show. `unknown` is never treated as |
| [OwnAssignment](../entities/OwnAssignment.md) | Type alias | 27 | `'queued' \| 'accepted' \| null` | The state of the assignment that gives this task to the agent, so that its own entry is not counted as other work. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `bestState` | `(states: RuntimeState[]) -> RuntimeState` | — | — |
| `runtimeState` | `(member: AgentTeamMemberStatus, own: OwnAssignment = null) -> RuntimeState` | — | — |
| `liveAssignment` | `(rows: AgentAssignmentReadItem[], purpose: 'execution' \| 'verification')` | — | — |
| `mayWaitForAgent` | `(task: Task, agentAssignee: boolean)` | — | Whether a task can be waiting for an agent at all, judged from the task alone. Ended, blocked, |
| `waitingStep` | `(task: Task, agentAssignee: boolean, execution: AgentAssignmentReadItem \| undefined, verification: AgentAssignmentReadItem \| undefined, now: number = Date.now()) -> WaitingStep \| null` | — | — |
| `waitingRoles` | `(plan: WaitingPlan, sources: WaitingSources) -> RoleWait[]` | — | The roles this step needs, in the order the work passes through them. |
