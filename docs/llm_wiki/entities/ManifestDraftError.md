# ManifestDraftError

**Location:** `frontend/src/features/agentTeamSetup/manifest.ts:33`
**Kind:** Class
**Bases:** `Error`
**Module:** [agentTeamSetup_manifest](../modules/agentTeamSetup_manifest.md)

## Description

A draft the page refuses before it asks the server. `rule` names the sentence the page shows for it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `rule` | `'manifest_not_object' \| 'secret_field_forbidden' \| 'secret_value_forbidden'` | Yes | — | — |
| `path` | `string` | Yes | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `constructor` | `(message: string, rule: ManifestDraftError['rule'], path: string)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ManifestDraftError (frontend/src/features/agentTeamSetup/manifest.ts)"]
    n1["Error"]
    n2["ManifestDraftError.constructor (frontend/src/features/agentTeamSetup/manifest.ts)"]
    n3["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agentTeamSetup_manifest.md"
    click n2 "../modules/agentTeamSetup_manifest.md"
    click n3 "../modules/requestFailure.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agentTeamSetup_manifest](../modules/agentTeamSetup_manifest.md) | 1 | `path`, `rule` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Error` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ManifestDraftError.constructor` | type_reference | [agentTeamSetup_manifest](../modules/agentTeamSetup_manifest.md) | — |
| `requestFailure` | import | [requestFailure](../modules/requestFailure.md) | — |
