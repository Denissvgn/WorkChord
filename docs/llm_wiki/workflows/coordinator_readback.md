# coordinator_readback

**Entry point:** `iteration_publish._coordinator_readback`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_supervisor](../modules/iteration_supervisor.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci.load_json`
2. `iteration_ci_jobs.Hold`
3. `iteration_supervisor.record_acceptance`
4. `iteration_ci.write_json_atomic`
5. `iteration_ci_jobs.Hold`
6. `iteration_ci.repeated`
7. `iteration_ci.write_json_atomic`
8. `iteration_ci.write_json_atomic`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)

## Behavior

This workflow starts at `iteration_publish._coordinator_readback`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
