# merge

**Entry point:** `iteration_supervisor._merge`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_supervisor](../modules/iteration_supervisor.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_publish._verified_observation`
2. `iteration_ci_jobs.Hold`
3. `iteration_ci.load_json`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.digest`
6. `iteration_publish.coordinator_client`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`
10. `iteration_publish._validate_provider_candidate`
11. `iteration_ci_jobs.Hold`
12. `iteration_ci_jobs.Hold`
13. `iteration_publish._coordinator_readback`
14. `iteration_publish.coordinator_client`
15. `iteration_ci_jobs.Hold`
16. `iteration_ci_jobs.Hold`
17. `iteration_publish._validate_provider_candidate`
18. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)

## Behavior

This workflow starts at `iteration_supervisor._merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

A new merge requires separate approval for the exact pull request and verified WorkChord task version, passing hosted checks, and a provider that can enforce the authorized base and candidate revisions when merging. With the default GitHub adapter, the supervisor holds new merges. If GitHub already reports a merge, the supervisor verifies the authorized base and candidate as its first and second parents and confirms that the target contains the merge commit before handing off to the reviewer.
