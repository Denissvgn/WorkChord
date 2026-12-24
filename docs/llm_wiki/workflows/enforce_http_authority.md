# enforce_http_authority

**Entry point:** `http_authority.enforce_http_authority`
**Modules involved:** [admin_read](../modules/admin_read.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [pm_harness_service](../modules/pm_harness_service.md), [pm_ownership_service](../modules/pm_ownership_service.md), [settings_read](../modules/settings_read.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `config.get_settings`
3. `app_authority.AuthorityError`
4. `app_authority.AuthorityError`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `app_authority.AuthorityError`
8. `admin_read.admin_read_route`
9. `app_authority.AuthorityError`
10. `admin_read.record_admin_read`
11. `commands.current_command`
12. `pm_ownership_service.begin_pm_command`
13. `pm_harness_service.observe_pm_harness`
14. `app_authority.AuthorityError`
15. `app_authority.AuthorityError`
16. `app_authority.AuthorityError`
17. `app_authority.AuthorityError`
18. `app_authority.AuthorityError`
19. `app_authority.require_project`
20. `app_authority.AuthorityError`
21. `settings_read.settings_reader`
22. `app_authority.AuthorityError`

## Touches

- [admin_read](../modules/admin_read.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [settings_read](../modules/settings_read.md)

## Behavior

This workflow starts at `http_authority.enforce_http_authority`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
