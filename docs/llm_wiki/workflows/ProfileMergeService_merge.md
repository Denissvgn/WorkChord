# ProfileMergeService_merge

**Entry point:** `profile_merge_service.ProfileMergeService.merge`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), [profile_merge_service](../modules/profile_merge_service.md), [snapshot_service](../modules/snapshot_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Apply a previewed merge under planning locks, or refuse without changing anything.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `commands.lock_iterations`
3. `commands.lock_backlog_project`
4. `supplier_quota_service.lock_actors`
5. `snapshot_service.SnapshotService`
6. `task_service.TaskService`
7. `app_authority.internal_authority`
8. `task_service.TaskService.reserve_task_version`
9. `app_authority.internal_authority`
10. `time.utc_now`
11. `task_service.TaskService.record_task_event`
12. `models_identity.CommandAudit`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_identity](../modules/models_identity.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [snapshot_service](../modules/snapshot_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `profile_merge_service.ProfileMergeService.merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
