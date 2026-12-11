# MemberConnection

**Location:** `frontend/src/features/agentTeamSetup/connectAgent.ts:102`
**Kind:** Interface
**Bases:** —
**Module:** [connectAgent](../modules/connectAgent.md)

## Description

_Auto-generated from `MemberConnection` in `frontend/src/features/agentTeamSetup/connectAgent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `state` | `MemberConnectionState` | Yes | — | — |
| `action` | `MemberConnectionAction` | Yes | — | — |
| `resumable` | `boolean` | Yes | — | — |
| `identity` | `RuntimeIdentityCondition \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MemberConnection (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["MemberConnectionSummary (frontend/src/components/team/ConnectionState.tsx)"]
    n3["frontend/src/components/team/directoryModel.ts"]
    n4["memberConnection (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/connectAgent.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/ConnectionState.md"
    click n3 "../modules/directoryModel.md"
    click n4 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [connectAgent](../modules/connectAgent.md) | 0 | `action`, `identity`, `resumable`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `MemberConnectionSummary` | type_reference | [ConnectionState](../modules/ConnectionState.md) | — |
| `directoryModel` | import | [directoryModel](../modules/directoryModel.md) | — |
| `memberConnection` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
