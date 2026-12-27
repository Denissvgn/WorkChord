# build_parser

**Entry point:** `iteration_publish.build_parser`
**Modules involved:** [iteration_advisory](../modules/iteration_advisory.md), [iteration_coordinator](../modules/iteration_coordinator.md), [iteration_delivery](../modules/iteration_delivery.md), [iteration_dispatch](../modules/iteration_dispatch.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_limits](../modules/iteration_limits.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md), [iteration_release](../modules/iteration_release.md), [iteration_supervisor](../modules/iteration_supervisor.md), [iteration_watch](../modules/iteration_watch.md), [subscription_sources](../modules/subscription_sources.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_coordinator.add_arguments`
2. `iteration_advisory.add_arguments`
3. `iteration_dispatch.add_arguments`
4. `iteration_delivery.add_arguments`
5. `iteration_release.add_arguments`
6. `iteration_supervisor.add_arguments`
7. `iteration_watch.add_arguments`
8. `iteration_limits.add_arguments`
9. `subscription_sources.add_arguments`
10. `iteration_supervisor.add_resume_arguments`
11. `iteration_hooks.add_hook_arguments`
12. `iteration_profiles.add_doctor_arguments`

## Touches

- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
- [iteration_watch](../modules/iteration_watch.md)
- [subscription_sources](../modules/subscription_sources.md)

## Behavior

This workflow starts at `iteration_publish.build_parser`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
