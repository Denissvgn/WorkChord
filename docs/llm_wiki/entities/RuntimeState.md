# RuntimeState

**Location:** `frontend/src/features/agentTeamSetup/waitingWork.ts:17`
**Kind:** Type alias
**Bases:** —
**Module:** [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md)
**Target:**

```typescript
'connected' | 'busy' | 'unknown' | 'stale' | 'unseen' | 'unacknowledged' | 'notReady' | 'unsupported' | 'setup' | 'missing'
```

## Description

Whether one agent can take the step, as far as the reads show. `unknown` is never treated as
reachable, and `connected` says only that contact is current, not that work can start.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RuntimeState (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n2["bestState (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n3["runtimeState (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agentTeamSetup_waitingWork.md"
    click n1 "../modules/WaitingWorkNotice.md"
    click n2 "../modules/agentTeamSetup_waitingWork.md"
    click n3 "../modules/agentTeamSetup_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WaitingWorkNotice` | import | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) | — |
| `bestState` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
| `runtimeState` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
