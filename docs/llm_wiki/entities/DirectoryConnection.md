# DirectoryConnection

**Location:** `frontend/src/components/team/directoryModel.ts:20`
**Kind:** Type alias
**Bases:** —
**Module:** [directoryModel](../modules/directoryModel.md)
**Target:**

```typescript
| { basis: 'team'; member: MemberConnection }
    | { basis: 'roster'; contact: RosterContact }
    | { basis: 'none' }
    | { basis: 'unknown' }
```

## Description

What a connection cell shows. `team`: the shared state from the server's team status, judged by the
topology's freshness limit. `roster`: last contact, for an actor the team status does not cover or
when that status cannot be read. `none`: a profile with no agent linked. `unknown`: the roster could
not be read.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DirectoryConnection (frontend/src/components/team/directoryModel.ts)"]
    n1["connectionLabelKey (frontend/src/components/team/directoryModel.ts)"]
    n2["frontend/src/components/team/TeamDirectory.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/TeamDirectory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [directoryModel](../modules/directoryModel.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `connectionLabelKey` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `TeamDirectory` | import | [TeamDirectory](../modules/TeamDirectory.md) | — |
