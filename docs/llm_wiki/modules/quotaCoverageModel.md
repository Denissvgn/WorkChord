# quotaCoverageModel Module

**Path:** `frontend/src/components/team/quotaCoverageModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/quotaCoverageModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/supplierQuota` | `AgentQuotaMode`, `AgentQuotaSource`, `SupplierAccount` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `agentQuotaCoverageKey`, `hasApprovedQuota`, `quotaModeKey` |
| Constants | `agentQuotaCoverageKey` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentQuotaCoveragePanel.tsx"]
    n1["frontend/src/components/team/quotaCoverageModel.ts"]
    n2["frontend/src/components/team/RegisterAgentDialog.tsx"]
    n3["frontend/src/types/supplierQuota.ts"]
    n0 --> n1
    n0 --> n3
    n1 --> n3
    n2 --> n1
    n2 --> n3
    click n0 "../modules/AgentQuotaCoveragePanel.md"
    click n1 "../modules/quotaCoverageModel.md"
    click n2 "../modules/RegisterAgentDialog.md"
    click n3 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) |
| Inbound | [RegisterAgentDialog](../modules/RegisterAgentDialog.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `quotaModeKey` | `(mode: AgentQuotaMode \| null)` | — | — |
| `hasApprovedQuota` | `(value: AgentQuotaSource, accounts: SupplierAccount[])` | — | — |
