# review

**Entry point:** `iteration_review.review`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_review](../modules/iteration_review.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci.load_json`
2. `iteration_ci_jobs.Hold`
3. `iteration_publish._journal_lock`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.digest`
6. `iteration_ci.load_json`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_review](../modules/iteration_review.md)

## Behavior

This workflow starts at `iteration_review.review`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
