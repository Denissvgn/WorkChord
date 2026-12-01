# run_hooks

**Entry point:** `iteration_hooks.run_hooks`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_profiles](../modules/iteration_profiles.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_ci_jobs.Hold`
3. `iteration_profiles.load_profiles`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.Hold`
6. `iteration_ci_jobs.Hold`
7. `iteration_profiles._path`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`
10. `iteration_ci_jobs.Hold`
11. `iteration_ci_jobs.Hold`
12. `iteration_ci.load_json`
13. `iteration_ci_jobs.Hold`
14. `iteration_ci.verify_qualification`
15. `iteration_ci_jobs.digest`
16. `iteration_ci_jobs.Hold`
17. `iteration_ci.write_json_atomic`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_profiles](../modules/iteration_profiles.md)

## Behavior

This workflow starts at `iteration_hooks.run_hooks`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

`run-hooks` requires a clean checkout at the requested commit and verifies that the authorized target branch still points to the supplied base. Selecting a hook also selects its prerequisites. A dependent hook runs only after every prerequisite passes or returns a reused result. The command records each hook’s status in a run journal and exits with code 2 if any hook fails, times out, is interrupted, or is held.
