# IterationService_close

**Entry point:** `iteration_service.IterationService.close`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [iteration_service](../modules/iteration_service.md), [models_identity](../modules/models_identity.md), [planning_input_context](../modules/planning_input_context.md), [services_work_metrics](../modules/services_work_metrics.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `planning_input_context.PlanningInputUnavailable`
3. `app_authority.require_project`
4. `commands.lock_iterations`
5. `commands.PlanningConflict`
6. `services_work_metrics.working_today`
7. `models_identity.CommandAudit`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [iteration_service](../modules/iteration_service.md)
- [models_identity](../modules/models_identity.md)
- [planning_input_context](../modules/planning_input_context.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `iteration_service.IterationService.close`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
