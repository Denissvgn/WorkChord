# PMOwnershipService_transfer_primary

**Entry point:** `pm_ownership_service.PMOwnershipService.transfer_primary`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [app_authority](../modules/app_authority.md), [models_identity](../modules/models_identity.md), [not_found](../modules/not_found.md), [pm_ownership_service](../modules/pm_ownership_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `app_authority.AuthorityError`
3. `app_authority.internal_authority`
4. `agent_team_setup.load_stored_agent_team_master`
5. `app_authority.AuthorityError`
6. `agent_team_setup.load_stored_agent_team_master`
7. `models_identity.CommandAudit`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [app_authority](../modules/app_authority.md)
- [models_identity](../modules/models_identity.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)

## Behavior

This workflow starts at `pm_ownership_service.PMOwnershipService.transfer_primary`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
