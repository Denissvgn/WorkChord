# ModelCardImportItem

**Location:** `frontend/src/types/agent.ts:296`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ModelCardImportItem` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `key` | `string` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `provider` | `string` | Yes | — | — |
| `tier_label` | `ModelCard['tier_label']` | No | — | — |
| `api_model_ids` | `string[]` | No | — | — |
| `weights` | `ModelCard['weights']` | No | — | — |
| `license` | `string \| null` | No | — | — |
| `pricing` | <pre><code>&#123;&#10;        currency&#63;&#58; string&#59;&#10;        input&#95;per&#95;million&#58; ModelCardPriceInput&#59;&#10;        output&#95;per&#95;million&#58; ModelCardPriceInput&#59;&#10;        cached&#95;input&#95;per&#95;million&#63;&#58; ModelCardPriceInput &#124; null&#59;&#10;        effective&#95;date&#63;&#58; string &#124; null&#59;&#10;        effective&#95;until&#63;&#58; string &#124; null&#59;&#10;        cliffs&#63;&#58; &#123;&#10;            threshold&#95;tokens&#58; number&#59;&#10;            input&#95;per&#95;million&#58; ModelCardPriceInput&#59;&#10;            output&#95;per&#95;million&#58; ModelCardPriceInput&#59;&#10;            cached&#95;input&#95;per&#95;million&#63;&#58; ModelCardPriceInput &#124; null&#59;&#10;        &#125;&#91;&#93;&#59;&#10;    &#125; &#124; null</code></pre> | No | — | — |
| `context_window` | `ModelCard['context_window']` | No | — | — |
| `max_output_tokens` | `ModelCard['max_output_tokens']` | No | — | — |
| `knowledge_cutoff` | `string \| null` | No | — | — |
| `modalities` | `string[]` | No | — | — |
| `speed` | `ModelCard['speed']` | No | — | — |
| `benchmarks` | `ModelCardBenchmark[]` | No | — | — |
| `domain_strengths` | `ModelCardDomainStrength[]` | No | — | — |
| `highlights` | `string[]` | No | — | — |
| `verdict` | `ModelCard['verdict']` | No | — | — |
| `sources` | `{ title: string; url: string }[]` | No | — | — |
| `verified_on` | `ModelCard['verified_on']` | No | — | — |
| `catalog_keys` | `string[]` | No | — | — |
| `create_only` | `boolean` | No | — | — |
| `expected_revision` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportItem (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ModelCardManagement.tsx"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ModelCardManagement.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `api_model_ids`, `benchmarks`, `catalog_keys`, `context_window`, `create_only`, `domain_strengths`, `expected_revision`, `highlights`, `key`, `knowledge_cutoff`, `license`, `max_output_tokens` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCardManagement` | import | [ModelCardManagement](../modules/ModelCardManagement.md) | — |
