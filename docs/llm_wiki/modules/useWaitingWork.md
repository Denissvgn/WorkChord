# useWaitingWork Module

**Path:** `frontend/src/components/tasks/useWaitingWork.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useWaitingWork.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/teamQueries` | `refusedRead` | — | compiler-dependent |
| `../../features/agentTeamSetup/waitingWork` | `RoleWait`, `TeamRead`, `WaitingStep` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/waitingWork` | `liveAssignment`, `mayWaitForAgent`, `waitingRoles`, `waitingStep` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../team/useDirectoryTeams` | `useDirectoryTeams` | — | compiler-dependent |
| `@tanstack/react-query` | `useQueries`, `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ContactReads`, `WaitingWork`, `useWaitingWork` |
| Constants | `READ_AGAIN_MS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/useWaitingWork.ts"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n2["frontend/src/components/team/useDirectoryTeams.ts"]
    n3["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n4["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n5["frontend/src/features/identity/identityContext.ts"]
    n6["frontend/src/features/identity/useReadOnly.ts"]
    n7["frontend/src/hooks/useAdminAccess.ts"]
    n8["frontend/src/services/agentService.ts"]
    n9["frontend/src/services/teamService.ts"]
    n10["frontend/src/types/task.ts"]
    n11["frontend/src/utils/protectedQueries.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n0 --> n10
    n0 --> n11
    n1 --> n0
    n1 --> n4
    n1 --> n10
    n2 --> n3
    n3 --> n8
    n4 --> n10
    n6 --> n5
    n7 --> n5
    click n0 "../modules/useWaitingWork.md"
    click n1 "../modules/WaitingWorkNotice.md"
    click n2 "../modules/useDirectoryTeams.md"
    click n3 "../modules/teamQueries.md"
    click n4 "../modules/agentTeamSetup_waitingWork.md"
    click n5 "../modules/identityContext.md"
    click n6 "../modules/useReadOnly.md"
    click n7 "../modules/useAdminAccess.md"
    click n8 "../modules/agentService.md"
    click n9 "../modules/teamService.md"
    click n10 "../modules/types_task.md"
    click n11 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) |
| Outbound | [useDirectoryTeams](../modules/useDirectoryTeams.md) |
| Outbound | [teamQueries](../modules/teamQueries.md) |
| Outbound | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [WaitingWork](../entities/WaitingWork.md) | Interface | 21 | — | — |
| [ContactReads](../entities/ContactReads.md) | Type alias | 19 | `'reading' \| 'restricted' \| 'failed' \| 'ready'` | `restricted`: the session may not read runtime contact. `failed`: it may, but the read did not succeed. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useWaitingWork` | `(task: Task, assignee: { agent: boolean; profileId: number \| null \| undefined })` | — | Why open agent work has not moved, from reads only: the task's assignments, the team status and |
