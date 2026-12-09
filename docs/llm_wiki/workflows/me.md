# me

**Entry point:** `identity.me`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [app_project_access](../modules/app_project_access.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [language_service](../modules/language_service.md), [routers_identity](../modules/routers_identity.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.resolve_http_identity`
2. `config.get_settings`
3. `http_authority.is_workspace_admin`
4. `language_service.resolve_runtime_ui_language`
5. `admin_elevation.current_elevation`
6. `http_authority.is_agent_admin_session`
7. `identity_service.renewable_until`
8. `identity_service.local_work_profile`
9. `app_project_access.project_access_notice`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [app_project_access](../modules/app_project_access.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [routers_identity](../modules/routers_identity.md)

## Behavior

This workflow starts at `identity.me`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
