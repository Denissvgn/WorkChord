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

Runs before every API route. Public paths, the onboarding acknowledgement and explicit public capabilities pass without identity. Otherwise the request must resolve to one principal; an agent's read-only admin session and other observers may send only their permitted reads and sign-out. An agent key holding `admin:read` (without full `admin`) that sends GET to a listed admin read is marked admin-read and read-only, and the read is audited. Other agent requests need a task, team or supplier scope matching the route, with a worker allowed to read its own supplier capacity. A bounded `X-Expected-Revisions` map is parsed into revision context, unclassified routes are refused, and sensitive admin writes from an admin session without a live elevation are refused with `step_up_required` before task writes check project permission.
