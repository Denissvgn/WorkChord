# waitingWork Module

**Path:** `frontend/src/test/fixtures/waitingWork.ts`

## Description

_Auto-generated from `frontend/src/test/fixtures/waitingWork.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentActorRosterItem`, `AgentAssignmentReadItem`, `AgentTeamMemberStatus`, `AgentTeamRole`, `AgentTeamStatus` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ACTOR`, `LAST_SEEN`, `NAMES`, `REVIEWER_PROFILE`, `WORKER_PROFILE`, `agentTask`, `assignment`, `defaultMembers`, `rosterActor`, `teamMember`, `teamStatus` |
| Constants | `WORKER_PROFILE`, `REVIEWER_PROFILE`, `ACTOR`, `NAMES`, `PROFILE`, `LAST_SEEN` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n1["frontend/src/test/fixtures/waitingWork.ts"]
    n2["frontend/src/types/agent.ts"]
    n3["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    n1 --> n3
    n2 --> n3
    click n0 "../modules/WaitingWorkNotice.test.md"
    click n1 "../modules/fixtures_waitingWork.md"
    click n2 "../modules/types_agent.md"
    click n3 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [WaitingWorkNotice.test](../modules/WaitingWorkNotice.test.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `teamMember` | `(role: AgentTeamRole, overrides: Partial<AgentTeamMemberStatus> = {}) -> AgentTeamMemberStatus` | — | — |
| `teamStatus` | `(members: AgentTeamMemberStatus[], topologyKey = 'delivery') -> AgentTeamStatus` | — | — |
| `defaultMembers` | `()` | — | — |
| `rosterActor` | `(role: AgentTeamRole, overrides: Partial<AgentActorRosterItem> = {})` | — | — |
| `assignment` | `(purpose: 'execution' \| 'verification', state: 'queued' \| 'accepted' = 'queued', overrides: Partial<AgentAssignmentReadItem> = {}) -> AgentAssignmentReadItem` | — | — |
| `agentTask` | `(overrides: Partial<Task> = {})` | — | — |
