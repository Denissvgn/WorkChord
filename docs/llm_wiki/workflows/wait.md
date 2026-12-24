# wait

**Entry point:** `iteration_watch.wait`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_throttle](../modules/iteration_throttle.md), [iteration_watch](../modules/iteration_watch.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_ci_jobs.Hold`
3. `iteration_ci_jobs.Hold`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci.load_json`
6. `iteration_ci_jobs.Hold`
7. `iteration_throttle.cooldown`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci.write_json_atomic`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_throttle](../modules/iteration_throttle.md)
- [iteration_watch](../modules/iteration_watch.md)

## Behavior

This workflow starts at `iteration_watch.wait`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
