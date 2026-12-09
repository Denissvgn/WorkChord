# DeliveryDependencyService_projection

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.projection`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [models_delivery_dependency](../modules/models_delivery_dependency.md), [not_found](../modules/not_found.md)

> Each delivery prerequisite of a task, whether it is ready, and why not.

Readiness is for starting the task: a task prerequisite without a target branch
that an agent verifier accepted and that awaits its merge counts
(``accepted_awaiting_merge``); a person's or operator's held acceptance counts once
the merge is verified and the prerequisite closed.
With ``for_acceptance`` only a closed, accepted prerequisite counts, as accepting
the task needs. A prerequisite with a target branch, and every prerequisite in an
iteration that requires merged prerequisites, needs its merge either way.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `app_authority.require_project`
3. `models_delivery_dependency.DeliveryDependency`
4. `accepted_prerequisites.awaiting_merge_approval`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [not_found](../modules/not_found.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService.projection`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
