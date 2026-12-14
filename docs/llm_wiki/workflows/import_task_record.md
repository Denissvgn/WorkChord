# import_task_record

**Entry point:** `export._import_task_record`
**Modules involved:** [commands](../modules/commands.md), [export](../modules/export.md), [schemas_task](../modules/schemas_task.md), [services_operating_teams](../modules/services_operating_teams.md)

> Import one task record after its parent has been persisted.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.teams_required`
2. `schemas_task.TaskCreate`
3. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [export](../modules/export.md)
- [schemas_task](../modules/schemas_task.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `export._import_task_record`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
