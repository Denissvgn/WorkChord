# AgentQuotaSourceFields Module

**Path:** `frontend/src/components/team/AgentQuotaSourceFields.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentQuotaSourceFields.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/supplierQuota` | `AgentQuotaSource`, `SupplierAccount` | Declaration | erased |
| `../common/Select` | `Select` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentQuotaSourceFields` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Select.tsx"]
    n1["frontend/src/components/team/AgentQuotaCoveragePanel.tsx"]
    n2["frontend/src/components/team/AgentQuotaSourceFields.tsx"]
    n3["frontend/src/components/team/RegisterAgentDialog.tsx"]
    n4["frontend/src/types/supplierQuota.ts"]
    n1 --> n2
    n1 --> n4
    n2 --> n0
    n2 --> n4
    n3 --> n0
    n3 --> n2
    n3 --> n4
    click n0 "../modules/Select.md"
    click n1 "../modules/AgentQuotaCoveragePanel.md"
    click n2 "../modules/AgentQuotaSourceFields.md"
    click n3 "../modules/RegisterAgentDialog.md"
    click n4 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) |
| Inbound | [RegisterAgentDialog](../modules/RegisterAgentDialog.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentQuotaSourceFields` | <pre><code>&#40;&#123; accounts&#44; value&#44; onChange&#44; disabled &#125;&#58; &#123;&#10;    accounts&#58; SupplierAccount&#91;&#93;&#59;&#10;    value&#58; AgentQuotaSource&#59;&#10;    onChange&#58; &#40;value&#58; AgentQuotaSource&#41; &#61;&#62; void&#59;&#10;    disabled&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
