# seed_operating_team

**Entry point:** `demo_workspace._seed_operating_team`
**Modules involved:** [demo_workspace](../modules/demo_workspace.md), [models_operating_teams](../modules/models_operating_teams.md), [models_project](../modules/models_project.md), [models_task](../modules/models_task.md), [task_brief_service](../modules/task_brief_service.md), [team_member](../modules/team_member.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `models_operating_teams.OperatingTeam`
2. `models_operating_teams.OperatingTeamMember`
3. `models_operating_teams.OperatingTeamMember`
4. `models_project.Initiative`
5. `team_member.TeamMember`
6. `models_task.Task`
7. `task_brief_service.render_brief`

## Touches

- [demo_workspace](../modules/demo_workspace.md)
- [models_operating_teams](../modules/models_operating_teams.md)
- [models_project](../modules/models_project.md)
- [models_task](../modules/models_task.md)
- [task_brief_service](../modules/task_brief_service.md)
- [team_member](../modules/team_member.md)

## Behavior

This workflow starts at `demo_workspace._seed_operating_team`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
