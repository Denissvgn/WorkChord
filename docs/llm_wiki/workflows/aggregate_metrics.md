# aggregate_metrics

**Entry point:** `work_metrics.aggregate_metrics`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [services_work_metrics](../modules/services_work_metrics.md), [task_acceptance](../modules/task_acceptance.md), [task_display_state](../modules/task_display_state.md), [time](../modules/time.md)

> Aggregate all authorized leaves in SQL, including inherited scheduling facets.

With ``matching``, return the tasks behind one count instead, chosen by the
same predicate, so a count and the list it opens always agree.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `app_authority._scope_conditions`
3. `task_display_state.state_clause`
4. `task_acceptance.acceptance_exists`
5. `task_display_state.displayed_state_expression`
6. `commands.HierarchyScopeError`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_display_state](../modules/task_display_state.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `work_metrics.aggregate_metrics`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
