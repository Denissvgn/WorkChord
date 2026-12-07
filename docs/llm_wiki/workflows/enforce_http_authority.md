# enforce_http_authority

**Entry point:** `http_authority.enforce_http_authority`
**Modules involved:** [admin_read](../modules/admin_read.md), [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [settings_read](../modules/settings_read.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `config.get_settings`
3. `authority.AuthorityError`
4. `authority.AuthorityError`
5. `authority.AuthorityError`
6. `authority.AuthorityError`
7. `admin_read.admin_read_route`
8. `authority.AuthorityError`
9. `admin_read.record_admin_read`
10. `authority.AuthorityError`
11. `authority.AuthorityError`
12. `authority.AuthorityError`
13. `authority.AuthorityError`
14. `authority.AuthorityError`
15. `authority.require_project`
16. `authority.AuthorityError`
17. `settings_read.settings_reader`
18. `authority.AuthorityError`

## Touches

- [admin_read](../modules/admin_read.md)
- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [settings_read](../modules/settings_read.md)

## Behavior

This workflow starts at `http_authority.enforce_http_authority`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
