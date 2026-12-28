# capture

**Entry point:** `subscription_sources.capture`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_limits](../modules/iteration_limits.md), [iteration_publish](../modules/iteration_publish.md), [subscription_sources](../modules/subscription_sources.md)

> Accept a live pipe. Never store the event, a conversation identifier or a session identifier.

To know an event again, the file keeps SHA-256 digests (of the session, of the token counts of its
last answer or of the Antigravity report, and of the figures) and the API time of the session.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_limits.now_utc`
3. `iteration_ci_jobs.Hold`
4. `iteration_limits.instant`
5. `iteration_ci_jobs.Hold`
6. `iteration_publish._journal_lock`
7. `iteration_ci.load_json`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`
10. `iteration_limits.instant`
11. `iteration_ci.write_json_atomic`
12. `iteration_ci.write_json_atomic`
13. `iteration_ci_jobs.Hold`
14. `iteration_ci_jobs.Hold`
15. `iteration_ci_jobs.Hold`
16. `iteration_ci.write_json_atomic`
17. `iteration_ci_jobs.Hold`
18. `iteration_ci.write_json_atomic`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_publish](../modules/iteration_publish.md)
- [subscription_sources](../modules/subscription_sources.md)

## Behavior

This workflow starts at `subscription_sources.capture`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
