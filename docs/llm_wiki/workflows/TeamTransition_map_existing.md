# TeamTransition_map_existing

**Entry point:** `team_transition.TeamTransition.map_existing`
**Modules involved:** [commands](../modules/commands.md), [http_authority](../modules/http_authority.md), [models_operating_teams](../modules/models_operating_teams.md), [project_service](../modules/project_service.md), [schemas_operating_teams](../modules/schemas_operating_teams.md), [schemas_project](../modules/schemas_project.md), [services_operating_teams](../modules/services_operating_teams.md), [team_service](../modules/team_service.md), [team_transition](../modules/team_transition.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `commands.lock_planning`
3. `services_operating_teams._actors`
4. `team_service.TeamService._require_profile_not_assigned_to_iteration`
5. `team_service.TeamService`
6. `commands.lock_iterations`
7. `project_service.ProjectService`
8. `schemas_project.ProjectUpdate`
9. `schemas_project.InitiativeUpdate`
10. `services_operating_teams.require_capacity_profile`
11. `services_operating_teams.resolve_project_team`
12. `commands.PlanningConflict`
13. `models_operating_teams.OperatingTeamEvent`
14. `schemas_operating_teams.TeamMappingResult`
15. `services_operating_teams.transition_report`

## Touches

- [commands](../modules/commands.md)
- [http_authority](../modules/http_authority.md)
- [models_operating_teams](../modules/models_operating_teams.md)
- [project_service](../modules/project_service.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [schemas_project](../modules/schemas_project.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_service](../modules/team_service.md)
- [team_transition](../modules/team_transition.md)

## Behavior

This workflow starts at `team_transition.TeamTransition.map_existing`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
