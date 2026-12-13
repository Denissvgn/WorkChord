# TaskModelChoiceService_save

**Entry point:** `task_model_choice.TaskModelChoiceService.save`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [quota_coverage](../modules/quota_coverage.md), [schemas_task](../modules/schemas_task.md), [schemas_task_model_choice](../modules/schemas_task_model_choice.md), [services_operating_teams](../modules/services_operating_teams.md), [services_task_model_choice](../modules/services_task_model_choice.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_service.TaskService`
2. `task_service.TaskService._lock_task_scope`
3. `commands.PlanningConflict`
4. `commands.PlanningConflict`
5. `services_operating_teams.resolve_project_team`
6. `quota_coverage.require_coverage`
7. `app_authority.internal_authority`
8. `commands.PlanningConflict`
9. `schemas_task.TaskUpdate`
10. `schemas_task_model_choice.TaskModelSaved`
11. `task_service.TaskService.record_task_event`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [quota_coverage](../modules/quota_coverage.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_model_choice](../modules/schemas_task_model_choice.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_task_model_choice](../modules/services_task_model_choice.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_model_choice.TaskModelChoiceService.save`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
