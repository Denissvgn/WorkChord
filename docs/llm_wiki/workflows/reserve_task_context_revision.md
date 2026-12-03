# reserve_task_context_revision

**Entry point:** `task_context_revision_service.reserve_task_context_revision`
**Modules involved:** [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [snapshot_service](../modules/snapshot_service.md), [task_context_revision_service](../modules/task_context_revision_service.md), [task_review_projection](../modules/task_review_projection.md), [task_service](../modules/task_service.md)

> Reserve the shared task version and append context evidence under its command owner.

``preserve_acceptance`` is only for revisions that record delivery evidence
without changing the accepted work: an observation of already linked
provider state (GitHub catch-up, refresh and webhooks), or linking the pull
request the accepted evidence names. An acceptance current before the
revision stays current after it, and the timeline records that with
``preservation_reason``. A predicate reads the accepted evidence only after
the task is locked. Every other context change leaves acceptance stale.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.command_transaction`
2. `snapshot_service.SnapshotService`
3. `task_review_projection.has_current_acceptance`
4. `task_service.TaskService.reserve_task_version`
5. `task_service.TaskService`
6. `models_agent.TaskEvent`
7. `models_agent.TaskEvent`

## Touches

- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_context_revision_service.reserve_task_context_revision`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
