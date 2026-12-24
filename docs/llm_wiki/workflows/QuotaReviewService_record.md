# QuotaReviewService_record

**Entry point:** `quota_review.QuotaReviewService.record`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [http_authority](../modules/http_authority.md), [iteration_service](../modules/iteration_service.md), [quota_review](../modules/quota_review.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `app_authority.AuthorityError`
3. `commands.lock_planning`
4. `commands.PlanningConflict`
5. `iteration_service.IterationService.get_planning_readiness_summary`
6. `iteration_service.IterationService`
7. `commands.PlanningConflict`
8. `commands.PlanningConflict`
9. `task_service.TaskService`
10. `task_service.TaskService.get_by_id`
11. `task_service.TaskService.task_to_response`
12. `commands.PlanningConflict`
13. `time.as_utc`
14. `time.utc_now`
15. `commands.PlanningConflict`
16. `task_service.TaskService.record_task_event`
17. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [http_authority](../modules/http_authority.md)
- [iteration_service](../modules/iteration_service.md)
- [quota_review](../modules/quota_review.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `quota_review.QuotaReviewService.record`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
