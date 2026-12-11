# RuntimeIdentityCondition

**Location:** `frontend/src/features/agentTeamSetup/connectAgent.ts:100`
**Kind:** Type alias
**Bases:** —
**Module:** [connectAgent](../modules/connectAgent.md)
**Target:**

```typescript
'stale' | 'changed' | 'refused'
```

## Description

A runtime identity condition shown beside the state: acknowledged under an earlier identity, replaced by another
instance (kept until an operator acknowledges the change in the member drawer), or an instance refused.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RuntimeIdentityCondition (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n1 --> n0
    click n0 "../modules/connectAgent.md"
    click n1 "../modules/directoryModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [connectAgent](../modules/connectAgent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `directoryModel` | import | [directoryModel](../modules/directoryModel.md) | — |
