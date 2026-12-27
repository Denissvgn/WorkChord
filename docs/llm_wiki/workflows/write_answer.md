# write_answer

**Entry point:** `iteration_advisory._write_answer`
**Modules involved:** [iteration_advisory](../modules/iteration_advisory.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.digest`
2. `iteration_publish._git`
3. `iteration_publish._git`
4. `iteration_ci.load_json`
5. `iteration_ci.load_json`
6. `iteration_ci.write_json_atomic`
7. `iteration_ci_jobs.digest`

## Touches

- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)

## Behavior

This workflow starts at `iteration_advisory._write_answer`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
