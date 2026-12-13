# ProjectService_create

**Entry point:** `project_service.ProjectService.create`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_project](../modules/models_project.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [project_service](../modules/project_service.md), [services_operating_teams](../modules/services_operating_teams.md)

> Create a project, optionally leaving commit ownership to the caller.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `services_operating_teams.require_scope`
3. `app_authority.require_operator`
4. `models_project.Project`
5. `outbound_webhook_service.emit_outbound_webhook_event`
6. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_project](../modules/models_project.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [project_service](../modules/project_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `project_service.ProjectService.create`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
