# seed_planning

**Entry point:** `demo_workspace._seed_planning`
**Modules involved:** [demo_workspace](../modules/demo_workspace.md), [models_calendar](../modules/models_calendar.md), [models_iteration](../modules/models_iteration.md), [models_project](../modules/models_project.md), [models_task](../modules/models_task.md), [team_member](../modules/team_member.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `models_calendar.Calendar`
2. `team_member.TeamMemberProfile`
3. `team_member.TeamMemberProfile`
4. `team_member.TeamMemberProfile`
5. `team_member.TeamMemberProfileSkill`
6. `team_member.TeamMemberProfileSkill`
7. `team_member.TeamMemberProfileSkill`
8. `models_project.Project`
9. `models_project.Project`
10. `models_iteration.Iteration`
11. `models_iteration.Iteration`
12. `team_member.TeamMember`
13. `models_task.Task`
14. `models_task.Task`
15. `models_task.Task`

## Touches

- [demo_workspace](../modules/demo_workspace.md)
- [models_calendar](../modules/models_calendar.md)
- [models_iteration](../modules/models_iteration.md)
- [models_project](../modules/models_project.md)
- [models_task](../modules/models_task.md)
- [team_member](../modules/team_member.md)

## Behavior

This workflow starts at `demo_workspace._seed_planning`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
