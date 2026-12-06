# ConnectActorSelection

**Location:** `frontend/src/components/team/ConnectAgentSteps.tsx:75`
**Kind:** Type alias
**Bases:** —
**Module:** [ConnectAgentSteps](../modules/ConnectAgentSteps.md)
**Target:**

```typescript
{ selectedActor?: string | null; onSelectActor?: (actorKey: string | null, options?: { replace?: boolean }) => void }
```

## Description

Which waiting actor a handoff is open for. A host that keeps it in the address passes `selectedActor` (the actor key) and
`onSelectActor`; without them the selection stays in this component's own state.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ConnectActorSelection (frontend/src/components/team/ConnectAgentSteps.tsx)"]
    n1["ConnectAgentSteps (frontend/src/components/team/ConnectAgentSteps.tsx)"]
    n1 --> n0
    click n0 "../modules/ConnectAgentSteps.md"
    click n1 "../modules/ConnectAgentSteps.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | type_reference | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
