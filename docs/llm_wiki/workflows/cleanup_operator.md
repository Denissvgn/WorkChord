# cleanup_operator

**Entry point:** `team.cleanup_operator`
**Modules involved:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [routers_agent](../modules/routers_agent.md), [routers_team](../modules/routers_team.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `app_authority.AuthorityError`
3. `routers_agent.workspace_admin_actor`

## Touches

- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [routers_agent](../modules/routers_agent.md)
- [routers_team](../modules/routers_team.md)

## Behavior

This workflow starts at `team.cleanup_operator`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
