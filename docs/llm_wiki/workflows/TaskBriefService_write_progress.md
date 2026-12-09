# TaskBriefService_write_progress

**Entry point:** `task_brief_service.TaskBriefService.write_progress`
**Modules involved:** [app_authority](../modules/app_authority.md), [identity_service](../modules/identity_service.md), [models_task_brief](../modules/models_task_brief.md), [task_brief_service](../modules/task_brief_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `app_authority.AuthorityError`
3. `identity_service.acting_principal_id`
4. `models_task_brief.TaskProgressRecord`

## Touches

- [app_authority](../modules/app_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_task_brief](../modules/models_task_brief.md)
- [task_brief_service](../modules/task_brief_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService.write_progress`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
