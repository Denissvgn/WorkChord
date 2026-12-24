# TaskDeliveryEvidence

**Location:** `frontend/src/types/task.ts:111`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

Verified review and delivery facts of submitted work; each state stands alone and `unknown` is not a result.
 A detail with no record is absent.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `artifact_revision` | `number` | Yes | — | — |
| `submission` | <pre><code>&#123;&#10;        actor&#95;id&#58; number&#59;&#10;        assignment&#95;id&#63;&#58; number &#124; null&#59;&#10;        run&#95;id&#58; number&#59;&#10;        commit&#95;sha&#63;&#58; string &#124; null&#59;&#10;        pull&#95;request&#63;&#58; string &#124; null&#59;&#10;        submitted&#95;at&#63;&#58; string &#124; null&#59;&#10;    &#125; &#124; null</code></pre> | No | — | — |
| `review` | <pre><code>&#123;&#10;        &#47;&#42;&#42; stale&#58; review must be assigned again&#46; approved&#58; an approval waits for the delivery merge&#46; &#42;&#47;&#10;        state&#58; &#39;unassigned&#39; &#124; &#39;assigned&#39; &#124; &#39;stale&#39; &#124; &#39;approved&#39; &#124; &#39;accepted&#39; &#124; &#39;unknown&#39;&#59;&#10;        assignment&#95;id&#63;&#58; number &#124; null&#59;&#10;        actor&#95;id&#63;&#58; number &#124; null&#59;&#10;        reviewer&#95;name&#63;&#58; string &#124; null&#59;&#10;        approval&#95;id&#63;&#58; number &#124; null&#59;&#10;        approver&#95;kind&#63;&#58; &#39;agent&#39; &#124; &#39;person&#39; &#124; &#39;operator&#39; &#124; null&#59;&#10;    &#125;</code></pre> | Yes | — | — |
| `checks` | <pre><code>&#123;&#10;        state&#58; &#39;unknown&#39; &#124; &#39;none&#39; &#124; &#39;pending&#39; &#124; &#39;success&#39; &#124; &#39;failure&#39;&#59;&#10;        total&#63;&#58; number &#124; null&#59;&#10;        observed&#95;at&#63;&#58; string &#124; null&#59;&#10;    &#125;</code></pre> | Yes | — | — |
| `merge` | <pre><code>&#123;&#10;        state&#58; &#39;unknown&#39; &#124; &#39;draft&#39; &#124; &#39;open&#39; &#124; &#39;closed&#95;unmerged&#39; &#124; &#39;head&#95;changed&#39; &#124; &#39;wrong&#95;target&#39; &#124; &#39;merged&#39;&#59;&#10;        target&#95;branch&#63;&#58; string &#124; null&#59;&#10;        head&#95;sha&#63;&#58; string &#124; null&#59;&#10;        merge&#95;commit&#95;sha&#63;&#58; string &#124; null&#59;&#10;        merged&#95;at&#63;&#58; string &#124; null&#59;&#10;        &#47;&#42;&#42; When GitHub last reported on the pull request&#46; &#42;&#47;&#10;        observed&#95;at&#63;&#58; string &#124; null&#59;&#10;    &#125;</code></pre> | Yes | — | — |
| `deployment` | <pre><code>&#123;&#10;        state&#58; &#39;unknown&#39; &#124; &#39;deployed&#39;&#59;&#10;        acceptance&#95;decision&#63;&#58; &#39;accepted&#39; &#124; &#39;blocked&#39; &#124; &#39;not&#95;run&#39; &#124; null&#59;&#10;        environment&#63;&#58; string &#124; null&#59;&#10;        source&#95;revision&#63;&#58; string &#124; null&#59;&#10;        release&#95;id&#63;&#58; number &#124; null&#59;&#10;        deployed&#95;at&#63;&#58; string &#124; null&#59;&#10;    &#125;</code></pre> | Yes | — | — |
| `next_owner` | `'worker' \| 'pm' \| 'reviewer' \| 'none'` | Yes | — | — |
| `last_activity_at` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskDeliveryEvidence (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/deliveryCases.test.tsx"]
    n2["frontend/src/components/tasks/deliveryReads.test.tsx"]
    n3["evidenceReviewer (frontend/src/components/tasks/useAgentRowFacts.ts)"]
    n4["frontend/src/components/tasks/useTaskDeliveryFacts.ts"]
    n5["frontend/src/features/deliveryState.ts"]
    n6["deliveryEvidence (frontend/src/test/fixtures/deliveryEvidence.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/deliveryCases.test.md"
    click n2 "../modules/deliveryReads.test.md"
    click n3 "../modules/useAgentRowFacts.md"
    click n4 "../modules/useTaskDeliveryFacts.md"
    click n5 "../modules/deliveryState.md"
    click n6 "../modules/deliveryEvidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `artifact_revision`, `checks`, `deployment`, `last_activity_at`, `merge`, `next_owner`, `review`, `submission` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `deliveryCases.test` | import | [deliveryCases.test](../modules/deliveryCases.test.md) | — |
| `deliveryReads.test` | import | [deliveryReads.test](../modules/deliveryReads.test.md) | — |
| `evidenceReviewer` | type_reference | [useAgentRowFacts](../modules/useAgentRowFacts.md) | — |
| `useTaskDeliveryFacts` | import | [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md) | — |
| `deliveryState` | import | [deliveryState](../modules/deliveryState.md) | — |
| `deliveryEvidence` | type_reference | [deliveryEvidence](../modules/deliveryEvidence.md) | — |
