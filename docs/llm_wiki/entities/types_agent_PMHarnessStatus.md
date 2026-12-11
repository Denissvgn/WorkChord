# PMHarnessStatus

**Location:** `frontend/src/types/agent.ts:1179`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `PMHarnessStatus` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `supplier_account_id` | `number \| null` | Yes | — | — |
| `model_binding_keys` | `string[]` | Yes | — | — |
| `legacy_runtime_instance_id` | `string \| null` | Yes | — | — |
| `legacy_acknowledged_at` | `string \| null` | Yes | — | — |
| `generation` | `number` | Yes | — | — |
| `sessions_required` | `boolean` | Yes | — | — |
| `active_installation_id` | `string \| null` | Yes | — | — |
| `expires_at` | `string \| null` | Yes | — | — |
| `installations` | <pre><code>&#123;&#10;        id&#58; string&#59;&#10;        label&#58; string&#59;&#10;        kind&#58; string&#59;&#10;        model&#95;binding&#95;key&#58; string&#59;&#10;        acknowledged&#95;at&#58; string &#124; null&#59;&#10;        grant&#95;expires&#95;at&#58; string&#59;&#10;        last&#95;seen&#95;at&#58; string &#124; null&#59;&#10;        revoked&#95;at&#58; string &#124; null&#59;&#10;        current&#58; boolean&#59;&#10;    &#125;&#91;&#93;</code></pre> | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessStatus (frontend/src/types/agent.ts)"]
    n1["frontend/src/services/agentService.ts"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `active_installation_id`, `expires_at`, `generation`, `installations`, `legacy_acknowledged_at`, `legacy_runtime_instance_id`, `model_binding_keys`, `sessions_required`, `supplier_account_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService` | import | [agentService](../modules/agentService.md) | — |
