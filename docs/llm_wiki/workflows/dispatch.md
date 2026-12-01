# dispatch

**Entry point:** `iteration_dispatch.dispatch`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_dispatch](../modules/iteration_dispatch.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_profiles.load_profiles`
3. `iteration_profiles._service_origin`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.Hold`
6. `iteration_publish._check_remote`
7. `iteration_publish._git`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`
10. `iteration_ci_jobs.digest`
11. `iteration_publish.GitHubCli`
12. `iteration_publish._journal_lock`
13. `iteration_ci.load_json`
14. `iteration_ci_jobs.Hold`
15. `iteration_publish._endpoint`
16. `iteration_ci_jobs.Hold`
17. `iteration_ci_jobs.Hold`
18. `iteration_ci_jobs.Hold`
19. `iteration_publish.WorkChordClient`
20. `iteration_ci_jobs.Hold`
21. `iteration_ci_jobs.Hold`
22. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)

## Behavior

This workflow starts at `iteration_dispatch.dispatch`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

`dispatch --consume` saves the worker’s begin request before sending it and uses the handoff ID as the idempotency key for retries after a lost response. It rechecks the reviewed source and physical slot before and after begin. If either check fails after WorkChord starts the run, dispatch records the run ID for the worker and withholds the launch receipt.
