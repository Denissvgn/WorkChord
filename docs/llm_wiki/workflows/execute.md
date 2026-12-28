# execute

**Entry point:** `iteration_supervisor.execute`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_supervisor](../modules/iteration_supervisor.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_ci.naming_files_beside`
3. `iteration_publish._journal_lock`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci.load_json`
6. `iteration_publish.GitHubCli`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)

## Behavior

This workflow starts at `iteration_supervisor.execute`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

The supervisor saves the prepared candidate before checking publication authority. On resume, it checks for an existing remote branch and draft pull request before retrying an interrupted publication write. Observed fulfillment requires confirmation from the saved atomic submission response or a replay with the original protected packet and submission key. Once worker readback confirms the submission, the journal hands off to the coordinator for canonical task readback.
