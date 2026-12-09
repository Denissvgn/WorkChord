# preview_prerequisite_policy

**Entry point:** `iterations.preview_prerequisite_policy`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [iteration_service](../modules/iteration_service.md), [iterations](../modules/iterations.md)

> Show the effect of a proposed policy without changing tasks or evidence.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_service.IterationService.get_by_id`
2. `iteration_service.IterationService`
3. `app_authority.require_project`
4. `delivery_dependency_service.DeliveryDependencyService`
5. `delivery_dependency_service.DeliveryDependencyService.projection`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [iteration_service](../modules/iteration_service.md)
- [iterations](../modules/iterations.md)

## Behavior

This workflow starts at `iterations.preview_prerequisite_policy`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
