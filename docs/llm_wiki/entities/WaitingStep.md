# WaitingStep

**Location:** `frontend/src/features/agentTeamSetup/waitingWork.ts:12`
**Kind:** Type alias
**Bases:** —
**Module:** [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md)
**Target:**

```typescript
'dispatch' | 'execution' | 'review' | 'reviewRouting' | 'unread' | 'reviewUnread'
```

## Description

What open agent work is waiting for: to be sent, to be begun, to be reviewed, or to be given to a
reviewer. The `unread` steps are for a session that may not read the task's assignments, so it
cannot tell whether work was sent or who reviews it.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WaitingStep (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n1["frontend/src/components/tasks/useWaitingWork.ts"]
    n2["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n3["waitingStep (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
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
| [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useWaitingWork` | import | [useWaitingWork](../modules/useWaitingWork.md) | — |
| `WaitingWorkNotice` | import | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) | — |
| `waitingStep` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
