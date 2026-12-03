# TaskDomainService__hold_for_merge

**Entry point:** `task_domain_service.TaskDomainService._hold_for_merge`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_status_log](../modules/task_status_log.md)

> Return prematurely closed work to Implemented without rewriting its history.

Progress, evidence, execution attribution and every review record stay as they
were; only the current acceptance is cleared, and the event records who had
accepted which version so the original closure stays attributable.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_merge_gate.merge_hold`
2. `task_brief_service.clear_acceptance`
3. `task_status_log.TaskStatusLog`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_status_log](../modules/task_status_log.md)

## Behavior

This workflow starts at `task_domain_service.TaskDomainService._hold_for_merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
