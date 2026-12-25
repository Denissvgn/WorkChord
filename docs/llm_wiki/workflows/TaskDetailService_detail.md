# TaskDetailService_detail

**Entry point:** `task_detail_service.TaskDetailService.detail`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [merge_approval_service](../modules/merge_approval_service.md), [schemas_task](../modules/schemas_task.md), [services_delivery_evidence](../modules/services_delivery_evidence.md), [task_approval_service](../modules/task_approval_service.md), [task_detail](../modules/task_detail.md), [task_detail_service](../modules/task_detail_service.md), [task_postponement_service](../modules/task_postponement_service.md), [task_routing_service](../modules/task_routing_service.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `task_service.TaskService.load_owner_names`
3. `task_service.TaskService`
4. `task_service.TaskService.task_to_response`
5. `task_service.TaskService`
6. `schemas_task.TaskAgentReadiness`
7. `task_routing_service.routing_check_on_read`
8. `delivery_merge_gate.merge_hold`
9. `merge_approval_service.latest_for_task`
10. `merge_approval_service.receipt`
11. `accepted_prerequisites.awaiting_merge_approval`
12. `accepted_prerequisites.acceptance_flags`
13. `services_delivery_evidence.annotate`
14. `task_approval_service.annotate`
15. `commands.PlanningConflict`
16. `task_postponement_service.open_postponement`
17. `task_postponement_service.postponement_record`
18. `task_approval_service.TaskApprovalService.read`
19. `task_approval_service.TaskApprovalService`
20. `task_detail.TaskDetailResponse`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [schemas_task](../modules/schemas_task.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_detail](../modules/task_detail.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_routing_service](../modules/task_routing_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_detail_service.TaskDetailService.detail`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
