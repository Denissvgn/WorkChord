# main__cbb30f8fb513

**Entry point:** `iteration_publish.main`
**Modules involved:** [iteration_advisory](../modules/iteration_advisory.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_coordinator](../modules/iteration_coordinator.md), [iteration_delivery](../modules/iteration_delivery.md), [iteration_dispatch](../modules/iteration_dispatch.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_limits](../modules/iteration_limits.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md), [iteration_review](../modules/iteration_review.md), [iteration_supervisor](../modules/iteration_supervisor.md), [subscription_sources](../modules/subscription_sources.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_coordinator.coordinate`
2. `iteration_delivery.deliver`
3. `subscription_sources.capture`
4. `iteration_limits.quota_check`
5. `iteration_dispatch.dispatch`
6. `iteration_advisory.advisory`
7. `iteration_advisory.check_hook_gate`
8. `iteration_hooks.run_hooks`
9. `iteration_ci.project_ci_jobs`
10. `iteration_ci_jobs.aggregate_components`
11. `iteration_advisory.check_contract_gate`
12. `iteration_ci_jobs.Hold`
13. `iteration_ci.collect_qualification`
14. `iteration_ci.write_json_atomic`
15. `iteration_ci.load_json`
16. `iteration_ci_jobs.Hold`
17. `iteration_ci_jobs.digest`
18. `iteration_review.renew_verification`
19. `iteration_review.review_status`
20. `iteration_review.review`
21. `iteration_profiles.main`
22. `iteration_supervisor.status`
23. `iteration_supervisor.execute`
24. `iteration_supervisor.execute`
25. `iteration_ci_jobs.Hold`

## Touches

- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_review](../modules/iteration_review.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
- [subscription_sources](../modules/subscription_sources.md)

## Behavior

This workflow starts at `iteration_publish.main`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
