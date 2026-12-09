# NetworkAccess

**Location:** `frontend/src/types/agent.ts:1010`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

How a remote host reaches the server, generated from its configured public origin.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `mode` | `'loopback_only' \| 'lan' \| 'public'` | Yes | — | — |
| `public_origin` | `string \| null` | Yes | — | — |
| `host` | `string \| null` | Yes | — | — |
| `port` | `number \| null` | Yes | — | — |
| `summary` | `string` | Yes | — | — |
| `certificate` | <pre><code>&#123;&#10;        sha256&#95;fingerprint&#58; string&#59;&#10;        sha256&#95;fingerprint&#95;openssl&#63;&#58; string&#59;&#10;        issuer&#58; string &#124; null&#59;&#10;        subject&#58; string &#124; null&#59;&#10;        not&#95;after&#58; string &#124; null&#59;&#10;        self&#95;signed&#58; boolean &#124; null&#59;&#10;        source&#58; &#39;certificate&#95;file&#39; &#124; &#39;configured&#95;fingerprint&#39;&#59;&#10;    &#125; &#124; null</code></pre> | Yes | — | — |
| `name_resolution_steps` | `NetworkAccessPlatformSteps[]` | Yes | — | — |
| `trust_steps` | `NetworkAccessPlatformSteps[]` | Yes | — | — |
| `notes` | `string[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `certificate`, `host`, `mode`, `name_resolution_steps`, `notes`, `port`, `public_origin`, `summary`, `trust_steps` |
