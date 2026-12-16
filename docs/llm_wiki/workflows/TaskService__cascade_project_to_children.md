# TaskService__cascade_project_to_children

**Entry point:** `task_service.TaskService._cascade_project_to_children`
**Modules involved:** [services_operating_teams](../modules/services_operating_teams.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_service](../modules/task_service.md)

> Cascade a project assignment to all descendants.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_domain_service.require_owner`
2. `services_operating_teams.require_assignee`
3. `services_operating_teams.clear_planned_choice`
4. `task_brief_service.clear_execution_evidence`

## Touches

- [services_operating_teams](../modules/services_operating_teams.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_service.TaskService._cascade_project_to_children`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
