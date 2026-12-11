# BindingCleanupPreview

**Location:** `frontend/src/services/teamService.ts:31`
**Kind:** Interface
**Bases:** —
**Module:** [teamService](../modules/teamService.md)

## Description

_Auto-generated from `BindingCleanupPreview` in `frontend/src/services/teamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `revision` | `string` | Yes | — | — |
| `agents` | `{ id: number; name: string; bindings: number }[]` | Yes | — | — |
| `bindings` | `number` | Yes | — | — |
| `hidden_by_catalog` | `number` | Yes | — | — |
| `live_work` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BindingCleanupPreview (frontend/src/services/teamService.ts)"]
    n1["frontend/src/components/team/ModelCleanupDialog.tsx"]
    n1 --> n0
    click n0 "../modules/teamService.md"
    click n1 "../modules/ModelCleanupDialog.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [teamService](../modules/teamService.md) | 0 | `agents`, `bindings`, `hidden_by_catalog`, `live_work`, `revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCleanupDialog` | import | [ModelCleanupDialog](../modules/ModelCleanupDialog.md) | — |
