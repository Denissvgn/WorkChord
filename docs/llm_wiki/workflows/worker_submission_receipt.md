# worker_submission_receipt

**Entry point:** `review_provenance.worker_submission_receipt`
**Modules involved:** [app_authority](../modules/app_authority.md), [execution_planning_window](../modules/execution_planning_window.md), [review_provenance](../modules/review_provenance.md), [time](../modules/time.md)

> Read the immutable work.submit receipt for the current evidence revision.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `time.as_utc`
3. `time.as_utc`
4. `execution_planning_window.candidate_version`

## Touches

- [app_authority](../modules/app_authority.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [review_provenance](../modules/review_provenance.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `review_provenance.worker_submission_receipt`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
