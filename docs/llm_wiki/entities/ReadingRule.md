# ReadingRule

**Location:** `frontend/src/features/quotaReading.ts:20`
**Kind:** Type alias
**Bases:** —
**Module:** [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md)
**Target:**

```typescript
'validity' | 'usedUp' | 'earlierHold' | 'reserved' | 'costLimit' | 'session' | 'noEnd'
```

## Description

What holds the work of an observation and what its times mean, by the server's state and reason. The
server's `expires_at` ends the state, which is not always the end of the hold: only `usedUp`,
`earlierHold` and `session` may show it as that. A pair that is not listed here names no time.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReadingRule (frontend/src/features/quotaReading.ts)"]
    n1["readingRule (frontend/src/features/quotaReading.ts)"]
    n1 --> n0
    click n0 "../modules/frontend_src_features_quotaReading.md"
    click n1 "../modules/frontend_src_features_quotaReading.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `readingRule` | type_reference | [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md) | — |
