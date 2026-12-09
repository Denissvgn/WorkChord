# task_review_queue

**Entry point:** `task_domain.task_review_queue`
**Modules involved:** [app_authority](../modules/app_authority.md), [routers_task_domain](../modules/routers_task_domain.md), [task_detail_service](../modules/task_detail_service.md), [task_review_projection](../modules/task_review_projection.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_detail_service.TaskDetailService`
2. `app_authority.require_project`
3. `task_review_projection.acting_reviewer_contributed`
4. `task_detail_service.TaskDetailService.page`

## Touches

- [app_authority](../modules/app_authority.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_review_projection](../modules/task_review_projection.md)

## Behavior

This workflow starts at `task_domain.task_review_queue`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
