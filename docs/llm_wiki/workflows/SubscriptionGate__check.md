# SubscriptionGate__check

**Entry point:** `iteration_limits.SubscriptionGate._check`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_limits](../modules/iteration_limits.md), [subscription_sources](../modules/subscription_sources.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_ci_jobs.Hold`
3. `iteration_ci.load_json`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.Hold`
6. `iteration_ci_jobs.Hold`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci_jobs.Hold`
9. `iteration_ci_jobs.Hold`
10. `iteration_ci_jobs.Hold`
11. `iteration_ci_jobs.Hold`
12. `iteration_ci_jobs.Hold`
13. `iteration_ci_jobs.Hold`
14. `iteration_ci_jobs.Hold`
15. `iteration_ci_jobs.Hold`
16. `iteration_ci.write_json_atomic`
17. `iteration_ci_jobs.Hold`
18. `subscription_sources.captured_reader`
19. `iteration_ci_jobs.Hold`
20. `iteration_ci_jobs.Hold`
21. `iteration_ci_jobs.Hold`
22. `iteration_ci_jobs.Hold`
23. `iteration_ci_jobs.Hold`
24. `iteration_ci_jobs.Hold`
25. `iteration_ci_jobs.Hold`
26. `iteration_ci.write_json_atomic`
27. `iteration_ci_jobs.Hold`
28. `iteration_ci.write_json_atomic`
29. `iteration_ci_jobs.Hold`
30. `iteration_ci_jobs.Hold`
31. `iteration_ci_jobs.Hold`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_limits](../modules/iteration_limits.md)
- [subscription_sources](../modules/subscription_sources.md)

## Behavior

This workflow starts at `iteration_limits.SubscriptionGate._check`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
