# supervised_rework_evidence

**Entry point:** `review_provenance.supervised_rework_evidence`
**Modules involved:** [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [execution_planning_window](../modules/execution_planning_window.md), [pm_ownership_service](../modules/pm_ownership_service.md), [review_provenance](../modules/review_provenance.md)

> Identify a strict supervised handback to the original actor, including previously issued rows.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `execution_planning_window.assignment_matches`
2. `app_authority.internal_authority`
3. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
4. `agent_team_setup_service.AgentTeamSetupService`
5. `pm_ownership_service.assignment_pm_at_issue`
6. `pm_ownership_service.assignment_pm_at_issue`
7. `app_authority.internal_authority`

## Touches

- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [review_provenance](../modules/review_provenance.md)

## Behavior

This workflow starts at `review_provenance.supervised_rework_evidence`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
