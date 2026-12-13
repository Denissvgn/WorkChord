# ModelCardImportReport

**Location:** `frontend/src/types/agent.ts:340`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ModelCardImportReport` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `dry_run` | `boolean` | Yes | — | — |
| `created` | `string[]` | Yes | — | — |
| `updated` | `string[]` | Yes | — | — |
| `unchanged` | `string[]` | Yes | — | — |
| `refused` | <pre><code>&#123;&#10;        index&#58; number&#59;&#10;        key&#58; string &#124; null&#59;&#10;        code&#58; string&#59;&#10;        message&#58; string&#59;&#10;        errors&#58; &#123; field&#58; string&#59; message&#58; string &#125;&#91;&#93;&#59;&#10;    &#125;&#91;&#93;</code></pre> | Yes | — | — |
| `audit_event_ids` | `number[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportReport (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ModelCardManagement.tsx"]
    n2["frontend/src/services/agentService.contract.test.ts"]
    n3["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ModelCardManagement.md"
    click n2 "../modules/agentService.contract.test.md"
    click n3 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `audit_event_ids`, `created`, `dry_run`, `refused`, `unchanged`, `updated` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCardManagement` | import | [ModelCardManagement](../modules/ModelCardManagement.md) | — |
| `agentService.contract.test` | import | [agentService.contract.test](../modules/agentService.contract.test.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
