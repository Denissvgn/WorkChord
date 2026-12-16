# OperatingTeamService_save

**Entry point:** `operating_teams.OperatingTeamService.save`
**Modules involved:** [commands](../modules/commands.md), [http_authority](../modules/http_authority.md), [models_operating_teams](../modules/models_operating_teams.md), [not_found](../modules/not_found.md), [schemas_operating_teams](../modules/schemas_operating_teams.md), [services_operating_teams](../modules/services_operating_teams.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `commands.lock_planning`
3. `models_operating_teams.OperatingTeam`
4. `not_found.NotFoundError`
5. `commands.PlanningConflict`
6. `commands.PlanningConflict`
7. `models_operating_teams.OperatingTeamMember`
8. `schemas_operating_teams.OperatingTeamResponse`
9. `models_operating_teams.OperatingTeamEvent`

## Touches

- [commands](../modules/commands.md)
- [http_authority](../modules/http_authority.md)
- [models_operating_teams](../modules/models_operating_teams.md)
- [not_found](../modules/not_found.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `operating_teams.OperatingTeamService.save`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
