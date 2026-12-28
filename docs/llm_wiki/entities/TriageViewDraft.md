# TriageViewDraft

**Location:** `frontend/src/components/triage/triageViewDraft.ts:7`
**Kind:** Interface
**Bases:** —
**Module:** [triageViewDraft](../modules/triageViewDraft.md)

## Description

What a save refused for an ended session keeps in this tab until the person has signed in again.
The key names the account, and the app clears such drafts when another account signs in.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `view` | `string \| null` | Yes | — | — |
| `name` | `string \| null` | Yes | — | — |
| `filters` | `TriageViewState` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TriageViewDraft (frontend/src/components/triage/triageViewDraft.ts)"]
    n1["readTriageViewDraft (frontend/src/components/triage/triageViewDraft.ts)"]
    n2["writeTriageViewDraft (frontend/src/components/triage/triageViewDraft.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/triageViewDraft.md"
    click n1 "../modules/triageViewDraft.md"
    click n2 "../modules/triageViewDraft.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [triageViewDraft](../modules/triageViewDraft.md) | 0 | `filters`, `name`, `view` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `readTriageViewDraft` | type_reference | [triageViewDraft](../modules/triageViewDraft.md) | — |
| `writeTriageViewDraft` | type_reference | [triageViewDraft](../modules/triageViewDraft.md) | — |
