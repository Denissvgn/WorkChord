# TeamFormProps

**Location:** `frontend/src/components/capacity/TeamForm.tsx:26`
**Kind:** Interface
**Bases:** —
**Module:** [TeamForm](../modules/TeamForm.md)

## Description

_Auto-generated from `TeamFormProps` in `frontend/src/components/capacity/TeamForm.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iterationId` | `number` | Yes | — | — |
| `projectId` | `number \| null` | No | — | — |
| `initialData` | `TeamMember` | No | — | — |
| `initialProfile` | `TeamMemberProfile` | No | — | — |
| `onSuccess` | `() => void` | Yes | — | — |
| `onCancel` | `() => void` | Yes | — | — |
| `onStateChange` | `(state: { dirty: boolean; pending: boolean }) => void` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamFormProps (frontend/src/components/capacity/TeamForm.tsx)"]
    n1["TeamForm (frontend/src/components/capacity/TeamForm.tsx)"]
    n1 --> n0
    click n0 "../modules/TeamForm.md"
    click n1 "../modules/TeamForm.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [TeamForm](../modules/TeamForm.md) | 0 | `initialData`, `initialProfile`, `iterationId`, `onCancel`, `onStateChange`, `onSuccess`, `projectId` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamForm` | type_reference | [TeamForm](../modules/TeamForm.md) | — |
