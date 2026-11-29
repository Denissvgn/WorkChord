# AgentWorkService__supervised_handoff

**Entry point:** `agent_work_service.AgentWorkService._supervised_handoff`
**Modules involved:** [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [execution_planning_window](../modules/execution_planning_window.md), [review_provenance](../modules/review_provenance.md)

> Decide whether pending lineage may begin as supervised legacy work.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `execution_planning_window.assignment_matches`
2. `review_provenance.different_publisher_required`
3. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
4. `agent_team_setup_service.AgentTeamSetupService`
5. `review_provenance.supervised_rework_evidence`

## Touches

- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [review_provenance](../modules/review_provenance.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._supervised_handoff`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
