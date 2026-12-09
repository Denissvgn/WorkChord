# IterationModelTargetService_set

**Entry point:** `quota_planning.IterationModelTargetService.set`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_supplier_quota](../modules/models_supplier_quota.md), [quota_planning](../modules/quota_planning.md)

> Set or clear the iteration's target for one model; the change applies on the next schedule run.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `app_authority.internal_authority`
3. `commands.PlanningConflict`
4. `commands.lock_iterations`
5. `app_authority.internal_authority`
6. `commands.PlanningConflict`
7. `models_supplier_quota.IterationModelTarget`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_supplier_quota](../modules/models_supplier_quota.md)
- [quota_planning](../modules/quota_planning.md)

## Behavior

This workflow starts at `quota_planning.IterationModelTargetService.set`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
