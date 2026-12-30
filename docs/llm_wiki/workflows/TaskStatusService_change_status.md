# TaskStatusService_change_status

**Entry point:** `task_status_service.TaskStatusService.change_status`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [language_service](../modules/language_service.md), [snapshot_service](../modules/snapshot_service.md), [task_brief_service](../modules/task_brief_service.md), [task_root_blocker_service](../modules/task_root_blocker_service.md), [task_status_service](../modules/task_status_service.md)

> Apply one valid direct transition and reconcile its ancestor chain.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `commands.PlanningConflict`
3. `app_authority.AuthorityError`
4. `commands.current_command`
5. `app_authority.require_project`
6. `task_brief_service.TaskBriefService.require_review`
7. `task_brief_service.TaskBriefService`
8. `language_service.resolve_runtime_ui_language`
9. `language_service.incomplete_dependency_message`
10. `task_root_blocker_service.TaskRootBlockerService.root_blocker`
11. `task_root_blocker_service.TaskRootBlockerService`
12. `task_root_blocker_service.root_blocker_suffix`
13. `accepted_prerequisites.accepted_unmerged`
14. `snapshot_service.SnapshotService`
15. `accepted_prerequisites.record_start`
16. `task_brief_service.TaskBriefService.record_review`
17. `task_brief_service.TaskBriefService`
18. `commands.commit_or_flush`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [language_service](../modules/language_service.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [task_status_service](../modules/task_status_service.md)

## Behavior

This workflow starts at `task_status_service.TaskStatusService.change_status`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
