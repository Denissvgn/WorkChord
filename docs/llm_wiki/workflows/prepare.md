# prepare

**Entry point:** `iteration_supervisor._prepare`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_supervisor](../modules/iteration_supervisor.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_publish._prepare_publication`
2. `iteration_ci.load_json`
3. `iteration_ci_jobs.digest`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci.load_json`
6. `iteration_ci_jobs.digest`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci_jobs.digest`
9. `iteration_ci_jobs.Hold`
10. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)

## Behavior

This workflow starts at `iteration_supervisor._prepare`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
