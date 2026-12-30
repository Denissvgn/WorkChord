# TaskRootBlockerService__own_blocker

**Entry point:** `task_root_blocker_service.TaskRootBlockerService._own_blocker`
**Modules involved:** [delivery_dependency_service](../modules/delivery_dependency_service.md), [language_service](../modules/language_service.md), [task_root_blocker_service](../modules/task_root_blocker_service.md), [task_status_service](../modules/task_status_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `language_service.localized`
2. `language_service.localized`
3. `language_service.localized`
4. `language_service.localized`
5. `language_service.localized`
6. `language_service.localized`
7. `delivery_dependency_service.DeliveryDependencyService.holds`
8. `delivery_dependency_service.DeliveryDependencyService`
9. `language_service.localized`
10. `language_service.localized`
11. `language_service.localized`
12. `task_status_service.schedule_refusal`

## Touches

- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [language_service](../modules/language_service.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [task_status_service](../modules/task_status_service.md)

## Behavior

This workflow starts at `task_root_blocker_service.TaskRootBlockerService._own_blocker`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
