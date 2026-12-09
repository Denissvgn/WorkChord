# TaskDetailService_my_work

**Entry point:** `task_detail_service.TaskDetailService.my_work`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [identity_service](../modules/identity_service.md), [task_acceptance](../modules/task_acceptance.md), [task_detail_service](../modules/task_detail_service.md), [task_domain_service](../modules/task_domain_service.md)

> Bounded human ownership queues, independent of exact-agent assignment decisions.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `identity_service.local_work_profile`
2. `task_acceptance.acceptance_exists`
3. `app_authority.require_project`
4. `task_domain_service.TaskDomainService.allowed_actions`
5. `task_domain_service.TaskDomainService`
6. `delivery_dependency_service.DeliveryDependencyService.ready`
7. `delivery_dependency_service.DeliveryDependencyService`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [identity_service](../modules/identity_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_domain_service](../modules/task_domain_service.md)

## Behavior

Builds a permission-scoped leaf-work query for the authenticated human owner, applies requested project/iteration/backlog scope, and reads a bounded live page. Action availability and delivery prerequisites classify each row into active, queued, blocked or awaiting-review work. Closed tasks lacking current attributed acceptance stay visible for reconciliation.
