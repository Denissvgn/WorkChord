# ModelCleanupPreview

**Location:** `frontend/src/services/teamService.ts:22`
**Kind:** Interface
**Bases:** —
**Module:** [teamService](../modules/teamService.md)

## Description

_Auto-generated from `ModelCleanupPreview` in `frontend/src/services/teamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `revision` | `string` | Yes | — | — |
| `disabled` | `string[]` | Yes | — | — |
| `duplicates` | `{ remove: string; keep: string }[]` | Yes | — | — |
| `bindings` | `number` | Yes | — | — |
| `remaining` | `number` | Yes | — | — |
| `blockers` | `string[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCleanupPreview (frontend/src/services/teamService.ts)"]
    n1["frontend/src/components/team/ModelCleanupDialog.tsx"]
    n1 --> n0
    click n0 "../modules/teamService.md"
    click n1 "../modules/ModelCleanupDialog.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [teamService](../modules/teamService.md) | 0 | `bindings`, `blockers`, `disabled`, `duplicates`, `remaining`, `revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCleanupDialog` | import | [ModelCleanupDialog](../modules/ModelCleanupDialog.md) | — |
