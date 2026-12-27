# TaskBriefService__require_finished_leaf

**Entry point:** `task_brief_service.TaskBriefService._require_finished_leaf`
**Modules involved:** [owner_acceptance](../modules/owner_acceptance.md), [refusal_next_steps](../modules/refusal_next_steps.md), [services_work_metrics](../modules/services_work_metrics.md), [task_brief_service](../modules/task_brief_service.md), [task_replacement_service](../modules/task_replacement_service.md)

> Refuse an owner's acceptance of work that is not ready for one, with a step that works in its state.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_replacement_service.require_acceptable`
2. `refusal_next_steps.ReviewRefused`
3. `refusal_next_steps.ReviewRefused`
4. `owner_acceptance.is_own_manual_work`
5. `services_work_metrics.effective_work_flags`
6. `refusal_next_steps.ReviewRefused`

## Touches

- [owner_acceptance](../modules/owner_acceptance.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService._require_finished_leaf`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
