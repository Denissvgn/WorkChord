# AgentTeamSetupService__status_for_topology

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._status_for_topology`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [pm_harness_service](../modules/pm_harness_service.md), [review_workload](../modules/review_workload.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_setup.load_stored_agent_team_master`
2. `time.utc_now`
3. `review_workload.workload_counts`
4. `agent_team_setup.AgentTeamRuntimeIdentityStatus`
5. `agent_team_setup.AgentTeamMemberLifecycle`
6. `pm_harness_service.PMHarnessService.status_for_member`
7. `pm_harness_service.PMHarnessService`
8. `agent_team_setup.AgentTeamRuntimeIdentityStatus`
9. `time.as_utc`
10. `time.as_utc`
11. `agent_team_setup.AgentTeamMemberStatus`
12. `agent_team_setup.AgentTeamSetupStep`
13. `agent_team_setup.AgentTeamSetupStep`
14. `agent_team_setup.AgentTeamSetupStep`
15. `agent_team_setup.AgentTeamSetupStep`
16. `agent_team_setup.AgentTeamSetupStep`
17. `agent_team_setup.AgentTeamSetupStep`
18. `agent_team_setup.AgentTeamSetupStep`
19. `agent_team_setup.AgentTeamStatusResponse`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [review_workload](../modules/review_workload.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._status_for_topology`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
