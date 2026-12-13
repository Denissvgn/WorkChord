# eligible_worker_profiles

**Entry point:** `team_eligibility.eligible_worker_profiles`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [supplier_limit_service](../modules/supplier_limit_service.md), [team_eligibility](../modules/team_eligibility.md)

> Recommend a shared row only if an eligible member can actually carry it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
3. `agent_team_setup_service.AgentTeamSetupService`
4. `agent_dispatchability.profile_dispatchability`
5. `agent_dispatchability.requesting_dispatch_team`
6. `quota_coverage.coverage_by_actor`
7. `supplier_limit_service.SupplierLimitService.binding_blockers`
8. `supplier_limit_service.SupplierLimitService`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `team_eligibility.eligible_worker_profiles`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
