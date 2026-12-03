# ReleaseDeployment

**Location:** `frontend/src/types/release.ts:17`
**Kind:** Interface
**Bases:** —
**Module:** [types_release](../modules/types_release.md)

## Description

One recorded deployment of a release: safe facts and the digest of its acceptance receipt.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `release_id` | `number` | Yes | — | — |
| `project_id` | `number` | Yes | — | — |
| `deployment_key` | `string` | Yes | — | — |
| `environment` | `string` | Yes | — | — |
| `source_revision` | `string` | Yes | — | — |
| `deployed_at` | `string` | Yes | — | — |
| `downtime_seconds` | `number \| null` | No | — | — |
| `recovery_point_reference` | `string \| null` | No | — | — |
| `acceptance_decision` | `ReleaseAcceptanceDecision \| string` | Yes | — | — |
| `receipt_digest` | `string \| null` | No | — | — |
| `recorded_via` | `string` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeployment (frontend/src/types/release.ts)"]
    n1["ReleaseDeploymentHistory (frontend/src/components/releases/ReleaseDeploymentHistory.tsx)"]
    n1 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/ReleaseDeploymentHistory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `acceptance_decision`, `created_at`, `deployed_at`, `deployment_key`, `downtime_seconds`, `environment`, `id`, `project_id`, `receipt_digest`, `recorded_via`, `recovery_point_reference`, `release_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ReleaseDeploymentHistory` | type_reference | [ReleaseDeploymentHistory](../modules/ReleaseDeploymentHistory.md) | — |
