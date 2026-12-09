# TeamListProps

**Location:** `frontend/src/components/capacity/TeamList.tsx:21`
**Kind:** Interface
**Bases:** —
**Module:** [TeamList](../modules/TeamList.md)

## Description

_Auto-generated from `TeamListProps` in `frontend/src/components/capacity/TeamList.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iterationId` | `number` | Yes | — | — |
| `layout` | `'cards' \| 'table'` | No | — | — |
| `onEdit` | `(member: TeamMember) => void` | Yes | — | — |
| `quota` | `Map<number, QuotaUtilization>` | No | — | — |
| `editingTarget` | `string \| null` | No | — | — |
| `onEditTarget` | `(key: string \| null) => void` | No | — | — |
| `readOnlyReason` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamListProps (frontend/src/components/capacity/TeamList.tsx)"]
    n1["TeamList (frontend/src/components/capacity/TeamList.tsx)"]
    n1 --> n0
    click n0 "../modules/TeamList.md"
    click n1 "../modules/TeamList.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [TeamList](../modules/TeamList.md) | 0 | `editingTarget`, `iterationId`, `layout`, `onEdit`, `onEditTarget`, `quota`, `readOnlyReason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamList` | type_reference | [TeamList](../modules/TeamList.md) | — |
