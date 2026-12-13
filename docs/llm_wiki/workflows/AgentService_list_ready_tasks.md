# AgentService_list_ready_tasks

**Entry point:** `agent_service.AgentService.list_ready_tasks`
**Modules involved:** [agent_readiness](../modules/agent_readiness.md), [agent_service](../modules/agent_service.md), [services_operating_teams](../modules/services_operating_teams.md), [supplier_limit_service](../modules/supplier_limit_service.md), [team_eligibility](../modules/team_eligibility.md), [time](../modules/time.md)

> Return claimable tasks with dependencies satisfied.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `services_operating_teams.teams_required`
3. `supplier_limit_service.SupplierLimitService.blocker`
4. `supplier_limit_service.SupplierLimitService`
5. `agent_readiness.evaluate_agent_readiness`
6. `team_eligibility.require_task_actor`

## Touches

- [agent_readiness](../modules/agent_readiness.md)
- [agent_service](../modules/agent_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_service.AgentService.list_ready_tasks`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
