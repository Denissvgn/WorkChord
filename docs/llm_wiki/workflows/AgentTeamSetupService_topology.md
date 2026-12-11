# AgentTeamSetupService_topology

**Entry point:** `agent_team_setup_service.AgentTeamSetupService.topology`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [pm_ownership_service](../modules/pm_ownership_service.md)

> Who is on the team, and which runtime reference runs each member.

An agent reads it on the status rule: an operator any topology, a PM only
its bound one. ``None`` is a person the route already admitted, who reads
any topology. Credential references never leave this method.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `agent_team_setup.AgentTeamTopologyResponse`
3. `pm_ownership_service.PMOwnershipService.list`
4. `pm_ownership_service.PMOwnershipService`
5. `agent_team_setup.AgentTeamTopologyMemberRead`
6. `agent_team_setup.AgentTeamTopologyResponse`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService.topology`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
