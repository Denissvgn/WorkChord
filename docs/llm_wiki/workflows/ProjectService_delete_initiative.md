# ProjectService_delete_initiative

**Entry point:** `project_service.ProjectService.delete_initiative`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [project_service](../modules/project_service.md), [services_operating_teams](../modules/services_operating_teams.md)

> Delete an initiative, leaving assigned projects intact.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `services_operating_teams.teams_required`
3. `app_authority.internal_authority`
4. `commands.PlanningConflict`
5. `outbound_webhook_service.emit_outbound_webhook_event`
6. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [project_service](../modules/project_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `project_service.ProjectService.delete_initiative`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
