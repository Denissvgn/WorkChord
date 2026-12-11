# PlanConflict

**Location:** `frontend/src/components/team/AgentManifestWorkflow.tsx:73`
**Kind:** Type alias
**Bases:** —
**Module:** [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md)
**Target:**

```typescript
| { kind: 'identity'; editor: string; draftKey: string; teamKey: string | null }
    | { kind: 'revision'; editor: string; expected: number | null; current: number | null }
```

## Description

Why a dry run was refused before planning. A draft for another topology cannot be
fixed by refreshing, only by naming the team; a revision change is fixed by reading
the team again. Each keeps the editor text it was found for.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) | 0 | — |
