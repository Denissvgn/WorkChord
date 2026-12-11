# binding_cleanup

**Entry point:** `model_binding_cleanup.binding_cleanup`
**Modules involved:** [commands](../modules/commands.md), [model_binding_cleanup](../modules/model_binding_cleanup.md), [models_agent](../modules/models_agent.md), [query_limits](../modules/query_limits.md), [schemas_team](../modules/schemas_team.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `query_limits.CollectionLimitExceededError`
3. `schemas_team.BindingCleanupAgent`
4. `schemas_team.BindingCleanupPreview`
5. `commands.PlanningConflict`
6. `commands.PlanningConflict`
7. `time.utc_now`
8. `models_agent.TaskEvent`

## Touches

- [commands](../modules/commands.md)
- [model_binding_cleanup](../modules/model_binding_cleanup.md)
- [models_agent](../modules/models_agent.md)
- [query_limits](../modules/query_limits.md)
- [schemas_team](../modules/schemas_team.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `model_binding_cleanup.binding_cleanup`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
