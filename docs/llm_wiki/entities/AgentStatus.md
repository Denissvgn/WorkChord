# AgentStatus

**Location:** `frontend/src/components/team/directoryModel.ts:37`
**Kind:** Interface
**Bases:** —
**Module:** [directoryModel](../modules/directoryModel.md)

## Description

What an agent's model and connection cells show.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `model` | `AgentModelBinding \| null \| undefined` | Yes | — | — |
| `connection` | `DirectoryConnection` | Yes | — | — |
| `identity` | `RuntimeIdentityCondition \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentStatus (frontend/src/components/team/directoryModel.ts)"]
    n1["agentStatus (frontend/src/components/team/directoryModel.ts)"]
    n2["connectionKey (frontend/src/components/team/directoryModel.ts)"]
    n3["modelKey (frontend/src/components/team/directoryModel.ts)"]
    n4["sameForAllActors (frontend/src/components/team/directoryModel.ts)"]
    n5["statusKnown (frontend/src/components/team/directoryModel.ts)"]
    n6["frontend/src/components/team/TeamDirectory.tsx"]
    n7["frontend/src/components/team/TeamProfileManager.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/directoryModel.md"
    click n3 "../modules/directoryModel.md"
    click n4 "../modules/directoryModel.md"
    click n5 "../modules/directoryModel.md"
    click n6 "../modules/TeamDirectory.md"
    click n7 "../modules/TeamProfileManager.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [directoryModel](../modules/directoryModel.md) | 0 | `connection`, `identity`, `model` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentStatus` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `connectionKey` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `modelKey` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `sameForAllActors` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `statusKnown` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `TeamDirectory` | import | [TeamDirectory](../modules/TeamDirectory.md) | — |
| `TeamProfileManager` | import | [TeamProfileManager](../modules/TeamProfileManager.md) | — |
