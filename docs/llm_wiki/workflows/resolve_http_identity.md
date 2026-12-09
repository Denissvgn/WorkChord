# resolve_http_identity

**Entry point:** `http_authority.resolve_http_identity`
**Modules involved:** [admin_key_usage](../modules/admin_key_usage.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [command_reason](../modules/command_reason.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [security](../modules/security.md), [session_service](../modules/session_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `identity_service.IdentityService`
3. `app_authority.internal_authority`
4. `agent_service.AgentService.authenticate`
5. `agent_service.AgentService`
6. `security.same_secret`
7. `app_authority.AuthorityError`
8. `app_authority.AuthorityError`
9. `app_authority.Authority`
10. `identity_service.IdentityService.actor_context`
11. `security.admin_api_key_is_valid`
12. `app_authority.AuthorityError`
13. `app_authority.AuthorityError`
14. `app_authority.AuthorityError`
15. `admin_key_usage.record_admin_key_use`
16. `app_authority.Authority`
17. `session_service._get_session_by_token`
18. `identity_service.digest`
19. `app_authority.AuthorityError`
20. `app_authority.AuthorityError`
21. `session_service._get_session_by_token`
22. `app_authority.AuthorityError`
23. `app_authority.AuthorityError`
24. `app_authority.AuthorityError`
25. `identity_service.IdentityService.context`
26. `app_authority.Authority`
27. `app_authority.Authority`
28. `app_authority.AuthorityError`
29. `app_authority.AuthorityError`
30. `app_authority.Authority`
31. `command_reason.decode_command_reason`
32. `app_authority.AuthorityError`

## Touches

- [admin_key_usage](../modules/admin_key_usage.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [command_reason](../modules/command_reason.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [security](../modules/security.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `http_authority.resolve_http_identity`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
