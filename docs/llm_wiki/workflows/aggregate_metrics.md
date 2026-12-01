# aggregate_metrics

**Entry point:** `work_metrics.aggregate_metrics`
**Modules involved:** [authority](../modules/authority.md), [commands](../modules/commands.md), [services_work_metrics](../modules/services_work_metrics.md), [task_acceptance](../modules/task_acceptance.md), [task_display_state](../modules/task_display_state.md), [time](../modules/time.md)

> Aggregate all authorized leaves in SQL, including inherited scheduling facets.

With ``matching``, return the tasks behind one count instead, chosen by the
same predicate, so a count and the list it opens always agree.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `authority._scope_conditions`
3. `task_display_state.state_clause`
4. `task_acceptance.acceptance_exists`
5. `task_display_state.displayed_state_expression`
6. `commands.HierarchyScopeError`

## Touches

- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_display_state](../modules/task_display_state.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `work_metrics.aggregate_metrics`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

Release totals and their matching task lists count an included closed leaf as accepted when independent review evidence supports its current acceptance. A manual closure without qualifying evidence contributes to implemented and acceptance-unknown totals. A recorded owner override remains in the task’s history and is distinct from an independent release acceptance.
