# DirectoryRow

**Location:** `frontend/src/components/team/directoryModel.ts:101`
**Kind:** Interface
**Bases:** —
**Module:** [directoryModel](../modules/directoryModel.md)

## Description

_Auto-generated from `DirectoryRow` in `frontend/src/components/team/directoryModel.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `key` | `string` | Yes | — | — |
| `kind` | `DirectoryKind` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `primaryTeam` | `string` | No | — | — |
| `profile` | `TeamMemberProfile \| null` | Yes | — | — |
| `actors` | `DirectoryActor[]` | Yes | — | — |
| `allowedRoles` | `DirectoryRole[]` | Yes | — | — |
| `skills` | `TeamMemberProfileSkill[]` | Yes | — | — |
| `status` | `AgentStatus \| null` | Yes | — | — |
| `rosterState` | `RosterState` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DirectoryRow (frontend/src/components/team/directoryModel.ts)"]
    n1["actorShortLabel (frontend/src/components/team/directoryModel.ts)"]
    n2["buildDirectory (frontend/src/components/team/directoryModel.ts)"]
    n3["distinctRole (frontend/src/components/team/directoryModel.ts)"]
    n4["heldRoles (frontend/src/components/team/directoryModel.ts)"]
    n5["profileBeneath (frontend/src/components/team/directoryModel.ts)"]
    n6["rowProfileName (frontend/src/components/team/directoryModel.ts)"]
    n7["sameForAllActors (frontend/src/components/team/directoryModel.ts)"]
    n8["singleAgent (frontend/src/components/team/directoryModel.ts)"]
    n9["frontend/src/components/team/TeamDirectory.tsx"]
    n10["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n11["frontend/src/components/team/TeamProfileManager.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/directoryModel.md"
    click n3 "../modules/directoryModel.md"
    click n4 "../modules/directoryModel.md"
    click n5 "../modules/directoryModel.md"
    click n6 "../modules/directoryModel.md"
    click n7 "../modules/directoryModel.md"
    click n8 "../modules/directoryModel.md"
    click n9 "../modules/TeamDirectory.md"
    click n10 "../modules/TeamProfileManager.test.md"
    click n11 "../modules/TeamProfileManager.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [directoryModel](../modules/directoryModel.md) | 0 | `actors`, `allowedRoles`, `key`, `kind`, `name`, `primaryTeam`, `profile`, `rosterState`, `skills`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `actorShortLabel` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `buildDirectory` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `distinctRole` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `heldRoles` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `profileBeneath` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `rowProfileName` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `sameForAllActors` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `singleAgent` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `TeamDirectory` | import | [TeamDirectory](../modules/TeamDirectory.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `TeamProfileManager` | import | [TeamProfileManager](../modules/TeamProfileManager.md) | — |
