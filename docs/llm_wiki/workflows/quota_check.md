# quota_check

**Entry point:** `iteration_limits.quota_check`
**Modules involved:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_limits](../modules/iteration_limits.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_profiles._read`
2. `iteration_profiles._service_origin`
3. `iteration_ci_jobs.Hold`
4. `iteration_publish.WorkChordClient`
5. `iteration_publish.WorkChordClient`
6. `iteration_publish.WorkChordClient.get`
7. `iteration_publish.WorkChordClient.get`
8. `iteration_ci_jobs.Hold`
9. `iteration_publish.WorkChordClient.get`
10. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)

## Behavior

This workflow starts at `iteration_limits.quota_check`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
