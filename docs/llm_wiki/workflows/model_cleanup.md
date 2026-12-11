# model_cleanup

**Entry point:** `model_catalog_cleanup.model_cleanup`
**Modules involved:** [commands](../modules/commands.md), [model_catalog_cleanup](../modules/model_catalog_cleanup.md), [models_agent](../modules/models_agent.md), [query_limits](../modules/query_limits.md), [schemas_team](../modules/schemas_team.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `query_limits.CollectionLimitExceededError`
3. `query_limits.CollectionLimitExceededError`
4. `schemas_team.ModelCleanupDuplicate`
5. `schemas_team.ModelCleanupPreview`
6. `commands.PlanningConflict`
7. `commands.PlanningConflict`
8. `time.utc_now`
9. `models_agent.TaskEvent`

## Touches

- [commands](../modules/commands.md)
- [model_catalog_cleanup](../modules/model_catalog_cleanup.md)
- [models_agent](../modules/models_agent.md)
- [query_limits](../modules/query_limits.md)
- [schemas_team](../modules/schemas_team.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `model_catalog_cleanup.model_cleanup`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
