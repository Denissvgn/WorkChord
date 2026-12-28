# triageViewDraft Module

**Path:** `frontend/src/components/triage/triageViewDraft.ts`

## Description

_Auto-generated from `frontend/src/components/triage/triageViewDraft.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./triageUtils` | `TriageViewState` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TriageViewDraft`, `readTriageViewDraft`, `removeTriageViewDraft`, `writeTriageViewDraft` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/triage/triageUtils.ts"]
    n1["frontend/src/components/triage/triageViewDraft.ts"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/triageUtils.md"
    click n1 "../modules/triageViewDraft.md"
    click n2 "../modules/useTriageSavedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Outbound | [triageUtils](../modules/triageUtils.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TriageViewDraft](../entities/TriageViewDraft.md) | Interface | 7 | — | What a save refused for an ended session keeps in this tab until the person has signed in again. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `readTriageViewDraft` | `(principalId: number) -> TriageViewDraft \| null` | — | — |
| `writeTriageViewDraft` | `(principalId: number, draft: TriageViewDraft)` | — | — |
| `removeTriageViewDraft` | `(principalId: number)` | — | — |
