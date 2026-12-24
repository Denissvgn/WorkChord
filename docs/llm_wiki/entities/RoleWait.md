# RoleWait

**Location:** `frontend/src/features/agentTeamSetup/waitingWork.ts:108`
**Kind:** Interface
**Bases:** —
**Module:** [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md)

## Description

_Auto-generated from `RoleWait` in `frontend/src/features/agentTeamSetup/waitingWork.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `role` | `AgentTeamRole` | Yes | — | — |
| `state` | `RuntimeState` | Yes | — | — |
| `candidates` | `Candidate[]` | Yes | — | — |
| `profileId` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoleWait (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1["frontend/src/components/tasks/useWaitingWork.ts"]
    n2["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n3["waitingRoles (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agentTeamSetup_waitingWork.md"
    click n1 "../modules/useWaitingWork.md"
    click n2 "../modules/WaitingWorkNotice.md"
    click n3 "../modules/agentTeamSetup_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | 0 | `candidates`, `profileId`, `role`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useWaitingWork` | import | [useWaitingWork](../modules/useWaitingWork.md) | — |
| `WaitingWorkNotice` | import | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) | — |
| `waitingRoles` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
