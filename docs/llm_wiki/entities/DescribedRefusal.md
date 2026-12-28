# DescribedRefusal

**Location:** `frontend/src/utils/describeRefusal.ts:9`
**Kind:** Interface
**Bases:** —
**Module:** [describeRefusal](../modules/describeRefusal.md)

## Description

_Auto-generated from `DescribedRefusal` in `frontend/src/utils/describeRefusal.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `message` | `string` | Yes | — | — |
| `details` | `RefusalDetails \| null` | Yes | — | — |
| `carriesStep` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DescribedRefusal (frontend/src/utils/describeRefusal.ts)"]
    n1["describeBlocker (frontend/src/utils/describeRefusal.ts)"]
    n2["describeFailedRead (frontend/src/utils/describeRefusal.ts)"]
    n3["describeRefusal (frontend/src/utils/describeRefusal.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/describeRefusal.md"
    click n1 "../modules/describeRefusal.md"
    click n2 "../modules/describeRefusal.md"
    click n3 "../modules/describeRefusal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [describeRefusal](../modules/describeRefusal.md) | 0 | `carriesStep`, `details`, `message` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `describeBlocker` | type_reference | [describeRefusal](../modules/describeRefusal.md) | — |
| `describeFailedRead` | type_reference | [describeRefusal](../modules/describeRefusal.md) | — |
| `describeRefusal` | type_reference | [describeRefusal](../modules/describeRefusal.md) | — |
