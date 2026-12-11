# AgentTeamRole

**Location:** `frontend/src/types/agent.ts:886`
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
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/components/team/TeamManifestForm.tsx"]
    n3["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n4["roleTemplate (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/TeamManifestForm.md"
    click n3 "../modules/connectAgent.md"
    click n4 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `TeamManifestForm` | import | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `roleTemplate` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
