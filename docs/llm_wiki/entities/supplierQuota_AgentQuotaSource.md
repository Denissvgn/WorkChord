# AgentQuotaSource

**Location:** `frontend/src/types/supplierQuota.ts:178`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `AgentQuotaSource` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `account_id` | `number \| null` | Yes | — | — |
| `free_local` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentQuotaSource (frontend/src/types/supplierQuota.ts)"]
    n1["AgentQuotaCoverage (frontend/src/types/supplierQuota.ts)"]
    n2["frontend/src/components/team/AgentQuotaCoveragePanel.tsx"]
    n3["AgentQuotaSourceFields (frontend/src/components/team/AgentQuotaSourceFields.tsx)"]
    n4["hasApprovedQuota (frontend/src/components/team/quotaCoverageModel.ts)"]
    n5["frontend/src/components/team/RegisterAgentDialog.tsx"]
    n6["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/supplierQuota.md"
    click n2 "../modules/AgentQuotaCoveragePanel.md"
    click n3 "../modules/AgentQuotaSourceFields.md"
    click n4 "../modules/quotaCoverageModel.md"
    click n5 "../modules/RegisterAgentDialog.md"
    click n6 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `account_id`, `free_local` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `AgentQuotaCoverage` | [supplierQuota](../modules/supplierQuota.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentQuotaCoveragePanel` | import | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) | — |
| `AgentQuotaSourceFields` | type_reference | [AgentQuotaSourceFields](../modules/AgentQuotaSourceFields.md) | — |
| `hasApprovedQuota` | type_reference | [quotaCoverageModel](../modules/quotaCoverageModel.md) | — |
| `RegisterAgentDialog` | import | [RegisterAgentDialog](../modules/RegisterAgentDialog.md) | — |
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
