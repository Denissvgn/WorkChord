# AgentTeamRole

**Location:** `frontend/src/types/agent.ts:990`
**Kind:** Type alias
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)
**Target:**

```typescript
'pm' | 'worker' | 'verifier'
```

## Description

_Auto-generated from `AgentTeamRole` in `frontend/src/types/agent.ts`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRole (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n2["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n3["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n4["frontend/src/components/team/TeamManifestForm.tsx"]
    n5["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n6["roleTemplate (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n7["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n8["rosterActor (frontend/src/test/fixtures/waitingWork.ts)"]
    n9["teamMember (frontend/src/test/fixtures/waitingWork.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/WaitingWorkNotice.test.md"
    click n2 "../modules/WaitingWorkNotice.md"
    click n3 "../modules/ConnectAgentSteps.md"
    click n4 "../modules/TeamManifestForm.md"
    click n5 "../modules/connectAgent.md"
    click n6 "../modules/connectAgent.md"
    click n7 "../modules/agentTeamSetup_waitingWork.md"
    click n8 "../modules/fixtures_waitingWork.md"
    click n9 "../modules/fixtures_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WaitingWorkNotice.test` | import | [WaitingWorkNotice.test](../modules/WaitingWorkNotice.test.md) | — |
| `WaitingWorkNotice` | import | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) | — |
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `TeamManifestForm` | import | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `roleTemplate` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `waitingWork` | import | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
| `rosterActor` | type_reference | [fixtures_waitingWork](../modules/fixtures_waitingWork.md) | — |
| `teamMember` | type_reference | [fixtures_waitingWork](../modules/fixtures_waitingWork.md) | — |
