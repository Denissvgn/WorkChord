# AgentQuotaCoverage

**Location:** `frontend/src/types/supplierQuota.ts:190`
**Kind:** Interface
**Bases:** `AgentQuotaSource`
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `AgentQuotaCoverage` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `role` | `string` | Yes | — | — |
| `enabled` | `boolean` | Yes | — | — |
| `revision` | `string` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |
| `mode` | `AgentQuotaMode \| null` | Yes | — | — |
| `local_runs` | `number` | Yes | — | — |
| `local_seconds` | `number` | Yes | — | — |
| `bindings` | <pre><code>Array&#60;QuotaModelIdentity &#38; &#123;&#10;        binding&#95;id&#58; number&#59;&#10;        local&#95;first&#58; boolean&#59;&#10;        mode&#58; AgentQuotaMode &#124; null&#59;&#10;        reason&#58; string &#124; null&#59;&#10;    &#125;&#62;</code></pre> | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentQuotaCoverage (frontend/src/types/supplierQuota.ts)"]
    n1["AgentQuotaSource (frontend/src/types/supplierQuota.ts)"]
    n2["frontend/src/components/team/AgentQuotaCoveragePanel.tsx"]
    n3["frontend/src/services/supplierQuotaService.ts"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/supplierQuota.md"
    click n2 "../modules/AgentQuotaCoveragePanel.md"
    click n3 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actor_id`, `bindings`, `enabled`, `local_runs`, `local_seconds`, `mode`, `name`, `reason`, `revision`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentQuotaSource` | [supplierQuota](../modules/supplierQuota.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentQuotaCoveragePanel` | import | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) | — |
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
