# WaitingPlan

**Location:** `frontend/src/features/agentTeamSetup/waitingWork.ts:172`
**Kind:** Interface
**Bases:** —
**Module:** [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md)

## Description

_Auto-generated from `WaitingPlan` in `frontend/src/features/agentTeamSetup/waitingWork.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `step` | `WaitingStep` | Yes | — | — |
| `execution` | `AgentAssignmentReadItem` | No | — | — |
| `verification` | `AgentAssignmentReadItem` | No | — | — |
| `assigneeProfileId` | `number \| null \| undefined` | Yes | — | — |
| `reviewerProfileId` | `number \| null \| undefined` | Yes | — | — |
| `reviewerIsPerson` | `boolean \| undefined` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WaitingPlan (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1["waitingRoles (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1 --> n0
    click n0 "../modules/agentTeamSetup_waitingWork.md"
    click n1 "../modules/agentTeamSetup_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | 0 | `assigneeProfileId`, `execution`, `reviewerIsPerson`, `reviewerProfileId`, `step`, `verification` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `waitingRoles` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
