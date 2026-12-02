# release

**Entry point:** `iteration_release.release`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_release](../modules/iteration_release.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_publish._journal_lock`
2. `iteration_ci_jobs.Hold`
3. `iteration_ci.load_json`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)

## Behavior

This workflow starts at `iteration_release.release`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
