# Candidate

**Location:** `frontend/src/features/agentTeamSetup/waitingWork.ts:86`
**Kind:** Interface
**Bases:** —
**Module:** [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md)

## Description

_Auto-generated from `Candidate` in `frontend/src/features/agentTeamSetup/waitingWork.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actorId` | `number \| null` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `state` | `RuntimeState` | Yes | — | — |
| `connection` | `MemberConnectionState \| null` | Yes | — | — |
| `lastSeen` | `string \| null` | Yes | — | — |
| `runtime` | `AgentRuntime` | Yes | — | — |
| `teamKey` | `string \| null` | Yes | — | — |
| `teamName` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Candidate (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n1 --> n0
    click n0 "../modules/agentTeamSetup_waitingWork.md"
    click n1 "../modules/WaitingWorkNotice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | 0 | `actorId`, `connection`, `lastSeen`, `name`, `runtime`, `state`, `teamKey`, `teamName` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WaitingWorkNotice` | import | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) | — |
