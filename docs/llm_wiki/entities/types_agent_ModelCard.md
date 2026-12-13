# ModelCard

**Location:** `frontend/src/types/agent.ts:271`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ModelCard` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `key` | `string` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `provider` | `string` | Yes | — | — |
| `tier_label` | `string \| null` | Yes | — | — |
| `weights` | `'open' \| 'closed'` | Yes | — | — |
| `pricing` | `ModelCardPricing \| null` | Yes | — | — |
| `context_window` | `number \| null` | Yes | — | — |
| `max_output_tokens` | `number \| null` | Yes | — | — |
| `modalities` | `string[]` | Yes | — | — |
| `speed` | `{ output_tokens_per_second?: number \| null; typical_task_seconds?: number \| null } \| null` | Yes | — | — |
| `benchmarks` | `ModelCardBenchmark[]` | Yes | — | — |
| `domain_strengths` | `ModelCardDomainStrength[]` | Yes | — | — |
| `highlights` | `string[]` | Yes | — | — |
| `verdict` | `string \| null` | Yes | — | — |
| `verified_on` | `string \| null` | Yes | — | — |
| `catalog_keys` | `string[]` | Yes | — | — |
| `state` | `ModelCardLifecycleState` | Yes | — | — |
| `revision` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCard (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/tasks/TaskReassign.capability.test.tsx"]
    n2["frontend/src/components/team/ModelCardManagement.tsx"]
    n3["cardAgents (frontend/src/components/team/modelCardsModel.ts)"]
    n4["distinctCardValues (frontend/src/components/team/modelCardsModel.ts)"]
    n5["domainTitle (frontend/src/components/team/modelCardsModel.ts)"]
    n6["filterCards (frontend/src/components/team/modelCardsModel.ts)"]
    n7["formatPrice (frontend/src/components/team/modelCardsModel.ts)"]
    n8["isPriceExpired (frontend/src/components/team/modelCardsModel.ts)"]
    n9["frontend/src/components/team/ModelCardsView.test.tsx"]
    n10["ModelCardsView (frontend/src/components/team/ModelCardsView.tsx)"]
    n11["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/TaskReassign.capability.test.md"
    click n2 "../modules/ModelCardManagement.md"
    click n3 "../modules/modelCardsModel.md"
    click n4 "../modules/modelCardsModel.md"
    click n5 "../modules/modelCardsModel.md"
    click n6 "../modules/modelCardsModel.md"
    click n7 "../modules/modelCardsModel.md"
    click n8 "../modules/modelCardsModel.md"
    click n9 "../modules/ModelCardsView.test.md"
    click n10 "../modules/ModelCardsView.md"
    click n11 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `benchmarks`, `catalog_keys`, `context_window`, `domain_strengths`, `highlights`, `id`, `key`, `max_output_tokens`, `modalities`, `name`, `pricing`, `provider` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskReassign.capability.test` | import | [TaskReassign.capability.test](../modules/TaskReassign.capability.test.md) | — |
| `ModelCardManagement` | import | [ModelCardManagement](../modules/ModelCardManagement.md) | — |
| `cardAgents` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `distinctCardValues` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `domainTitle` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `filterCards` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `formatPrice` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `isPriceExpired` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `ModelCardsView.test` | import | [ModelCardsView.test](../modules/ModelCardsView.test.md) | — |
| `ModelCardsView` | type_reference | [ModelCardsView](../modules/ModelCardsView.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
