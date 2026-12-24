# reviewer_check

**Entry point:** `iteration_watch.reviewer_check`
**Modules involved:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_watch](../modules/iteration_watch.md), [reviewer_preflight](../modules/reviewer_preflight.md)

> Use only the configured project PM reader, never the dispatch administrator.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_profiles._read`
2. `iteration_ci_jobs.Hold`
3. `iteration_ci_jobs.Hold`
4. `iteration_ci_jobs.Hold`
5. `reviewer_preflight.check_reviewer`
6. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_watch](../modules/iteration_watch.md)
- [reviewer_preflight](../modules/reviewer_preflight.md)

## Behavior

This workflow starts at `iteration_watch.reviewer_check`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
