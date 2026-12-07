# me

**Entry point:** `identity.me`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.resolve_http_identity`
2. `config.get_settings`
3. `http_authority.is_workspace_admin`
4. `admin_elevation.current_elevation`
5. `http_authority.is_agent_admin_session`
6. `identity_service.renewable_until`
7. `identity_service.local_work_profile`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)

## Behavior

This workflow starts at `identity.me`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
