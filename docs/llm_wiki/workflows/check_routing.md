# check_routing

**Entry point:** `task_routing_service.check_routing`
**Modules involved:** [services_operating_teams](../modules/services_operating_teams.md), [task_routing](../modules/task_routing.md), [task_routing_service](../modules/task_routing_service.md), [team_eligibility](../modules/team_eligibility.md)

> Check one routing against one assignee under the project's policy and offer a consistent one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_routing.RoutingCheck`
2. `task_routing.RoutingIssue`
3. `task_routing.RoutingIssue`
4. `task_routing.RoutingCheck`
5. `services_operating_teams.resolve_project_team`
6. `team_eligibility.project_actors`
7. `team_eligibility.project_actors`
8. `task_routing.RoutingCheck`

## Touches

- [services_operating_teams](../modules/services_operating_teams.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `task_routing_service.check_routing`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
