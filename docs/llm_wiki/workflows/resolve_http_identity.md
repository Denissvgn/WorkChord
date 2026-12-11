# resolve_http_identity

**Entry point:** `http_authority.resolve_http_identity`
**Modules involved:** [admin_key_usage](../modules/admin_key_usage.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [command_reason](../modules/command_reason.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [pm_harness_service](../modules/pm_harness_service.md), [security](../modules/security.md), [session_service](../modules/session_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `identity_service.IdentityService`
3. `pm_harness_service.is_pm_harness_credential`
4. `security.same_secret`
5. `app_authority.AuthorityError`
6. `app_authority.internal_authority`
7. `agent_service.AgentService.authenticate`
8. `agent_service.AgentService`
9. `security.same_secret`
10. `app_authority.AuthorityError`
11. `app_authority.AuthorityError`
12. `app_authority.Authority`
13. `identity_service.IdentityService.actor_context`
14. `security.admin_api_key_is_valid`
15. `app_authority.AuthorityError`
16. `app_authority.AuthorityError`
17. `app_authority.AuthorityError`
18. `admin_key_usage.record_admin_key_use`
19. `app_authority.Authority`
20. `session_service._get_session_by_token`
21. `identity_service.digest`
22. `app_authority.AuthorityError`
23. `app_authority.AuthorityError`
24. `session_service._get_session_by_token`
25. `app_authority.AuthorityError`
26. `app_authority.AuthorityError`
27. `app_authority.AuthorityError`
28. `identity_service.IdentityService.context`
29. `app_authority.Authority`
30. `app_authority.Authority`
31. `app_authority.AuthorityError`
32. `app_authority.AuthorityError`
33. `app_authority.Authority`
34. `command_reason.decode_command_reason`
35. `app_authority.AuthorityError`

## Touches

- [admin_key_usage](../modules/admin_key_usage.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [command_reason](../modules/command_reason.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [security](../modules/security.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `http_authority.resolve_http_identity`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
