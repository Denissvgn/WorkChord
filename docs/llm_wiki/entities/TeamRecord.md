# TeamRecord

**Location:** `frontend/src/navigation/teamRecords.ts:1`
**Kind:** Type alias
**Bases:** —
**Module:** [teamRecords](../modules/teamRecords.md)
**Target:**

```typescript
| { tab: 'members'; profileId: number }
    | { tab: 'members'; actorId: number }
    | { tab: 'models'; bindingId: number }
    | { tab: 'models'; catalogKey: string }
    | { tab: 'models'; modelTask: number }
    | { tab: 'cards'; cardKey: string }
    | { tab: 'quotas'; accountId?: number; actorId?: number }
    | { tab: 'connect'; profileId?: number; team?: string; actor?: string; createTeam?: 1 }
    | { tab: 'teams'; team?: string }
```

## Description

_Auto-generated from `TeamRecord` in `frontend/src/navigation/teamRecords.ts`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamRecord (frontend/src/navigation/teamRecords.ts)"]
    n1["TeamRecordLink (frontend/src/components/team/TeamRecordLink.tsx)"]
    n2["teamCollection (frontend/src/navigation/teamRecords.ts)"]
    n3["teamRecordHref (frontend/src/navigation/teamRecords.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/teamRecords.md"
    click n1 "../modules/TeamRecordLink.md"
    click n2 "../modules/teamRecords.md"
    click n3 "../modules/teamRecords.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [teamRecords](../modules/teamRecords.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamRecordLink` | type_reference | [TeamRecordLink](../modules/TeamRecordLink.md) | — |
| `teamCollection` | type_reference | [teamRecords](../modules/teamRecords.md) | — |
| `teamRecordHref` | type_reference | [teamRecords](../modules/teamRecords.md) | — |
