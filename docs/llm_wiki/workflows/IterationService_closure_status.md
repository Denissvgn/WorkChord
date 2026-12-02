# IterationService_closure_status

**Entry point:** `iteration_service.IterationService.closure_status`
**Modules involved:** [config](../modules/config.md), [iteration_service](../modules/iteration_service.md), [schemas_iteration](../modules/schemas_iteration.md), [services_work_metrics](../modules/services_work_metrics.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `services_work_metrics.included_work_ids`
3. `schemas_iteration.IterationClosure`

## Touches

- [config](../modules/config.md)
- [iteration_service](../modules/iteration_service.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `iteration_service.IterationService.closure_status`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
