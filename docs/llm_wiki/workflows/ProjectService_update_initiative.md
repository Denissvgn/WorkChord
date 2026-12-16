# ProjectService_update_initiative

**Entry point:** `project_service.ProjectService.update_initiative`
**Modules involved:** [commands](../modules/commands.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [project_service](../modules/project_service.md), [services_operating_teams](../modules/services_operating_teams.md)

> Apply a partial initiative update.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `commands.PlanningConflict`
3. `services_operating_teams.require_scope`
4. `outbound_webhook_service.emit_outbound_webhook_event`
5. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [project_service](../modules/project_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `project_service.ProjectService.update_initiative`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
