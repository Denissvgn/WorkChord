# RequestErrorStateProps

**Location:** `frontend/src/components/team/RequestFailureText.tsx:18`
**Kind:** Type alias
**Bases:** —
**Module:** [RequestFailureText](../modules/RequestFailureText.md)
**Target:**

```typescript
Omit<ComponentProps<typeof QueryErrorState>, 'error' | 'message' | 'children' | 'fallback'> & {
    error: unknown;
    /** What could not be done, said before what went wrong. */
    lead?: string;
    /** The failed request changes something, so a lost answer leaves the outcome unknown. */
    write?: boolean;
}
```

## Description

_Auto-generated from `RequestErrorStateProps` in `frontend/src/components/team/RequestFailureText.tsx`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RequestErrorStateProps (frontend/src/components/team/RequestFailureText.tsx)"]
    n1["RequestErrorState (frontend/src/components/team/RequestFailureText.tsx)"]
    n1 --> n0
    click n0 "../modules/RequestFailureText.md"
    click n1 "../modules/RequestFailureText.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [RequestFailureText](../modules/RequestFailureText.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `RequestErrorState` | type_reference | [RequestFailureText](../modules/RequestFailureText.md) | — |
