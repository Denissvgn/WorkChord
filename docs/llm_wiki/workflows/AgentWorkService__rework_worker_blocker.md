# AgentWorkService__rework_worker_blocker

**Entry point:** `agent_work_service.AgentWorkService._rework_worker_blocker`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [services_operating_teams](../modules/services_operating_teams.md), [team_eligibility](../modules/team_eligibility.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.resolve_project_team`
2. `team_eligibility.project_actors`
3. `config.get_settings`
4. `app_authority.internal_authority`
5. `identity_service.IdentityService.context`
6. `identity_service.IdentityService`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._rework_worker_blocker`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
