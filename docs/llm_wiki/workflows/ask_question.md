# ask_question

**Entry point:** `iteration_advisory._ask_question`
**Modules involved:** [iteration_advisory](../modules/iteration_advisory.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_supervisor](../modules/iteration_supervisor.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_publish.require_frozen_candidate`
2. `iteration_ci.load_json`
3. `iteration_ci.project_ci_jobs`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci.write_json_atomic`
6. `iteration_supervisor._task_basis`
7. `iteration_ci.write_json_atomic`
8. `iteration_ci.write_json_atomic`
9. `iteration_ci_jobs.digest`

## Touches

- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)

## Behavior

This workflow starts at `iteration_advisory._ask_question`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
