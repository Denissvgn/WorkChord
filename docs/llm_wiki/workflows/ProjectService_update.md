# ProjectService_update

**Entry point:** `project_service.ProjectService.update`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [project_service](../modules/project_service.md), [services_operating_teams](../modules/services_operating_teams.md), [time](../modules/time.md)

> Apply a partial project update, optionally deferring the commit.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `app_authority.require_operator`
3. `app_authority.require_operator`
4. `services_operating_teams.require_scope`
5. `time.as_utc`
6. `outbound_webhook_service.emit_outbound_webhook_event`
7. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [project_service](../modules/project_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `project_service.ProjectService.update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
