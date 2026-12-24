# record_quota_review

**Entry point:** `record_quota_review` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [iterations](../modules/iterations.md), [quota_review](../modules/quota_review.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as record_quota_review
    participant p1 as QuotaReviewService(…).record
    participant p2 as QuotaReviewService
    p0-->>p1: QuotaReviewService(…).record(iteration_id, data)
    p0->>p2: QuotaReviewService
```

> Call sequence diagram shows 2 of 2 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 6, emitted: 6, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. record_quota_review"]
    s2["2. QuotaReviewService(…).record"]
    s3["3. QuotaReviewService"]
    s1 -. "QuotaReviewService(…).record(iteration_id, data)" .-> s2
    s1 -->|"QuotaReviewService(db)"| s3
    click s1 "../modules/iterations.md"
    click s3 "../modules/quota_review.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `record_quota_review` | `iteration_id: int`, `data: QuotaReviewDecision`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `QuotaReviewService(…).record` | - | - | - | - |
| `QuotaReviewService` | `db` | - | `self.db` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| record_quota_review | QuotaReviewService(…).record | 260 | `QuotaReviewService(db).record(iteration_id, data)` |
| record_quota_review | QuotaReviewService | 260 | `QuotaReviewService(db)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `record_quota_review` | `QuotaReviewService(db).record` | 260 |

## Behavior

This flow starts at `record_quota_review` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
