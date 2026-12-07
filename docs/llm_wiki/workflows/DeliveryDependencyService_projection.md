# DeliveryDependencyService_projection

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.projection`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [authority](../modules/authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [models_delivery_dependency](../modules/models_delivery_dependency.md)

> Each delivery prerequisite of a task, whether it is ready, and why not.

Readiness is for starting the task: a task prerequisite without a target branch
that is accepted and awaiting its merge counts (``accepted_awaiting_merge``).
With ``for_acceptance`` only a closed, accepted prerequisite counts, as accepting
the task needs. A prerequisite with a target branch, and every prerequisite in an
iteration that requires merged prerequisites, needs its merge either way.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.require_project`
2. `models_delivery_dependency.DeliveryDependency`
3. `accepted_prerequisites.awaiting_merge_approval`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [authority](../modules/authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService.projection`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
