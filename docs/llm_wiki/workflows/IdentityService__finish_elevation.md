# IdentityService__finish_elevation

**Entry point:** `identity_service.IdentityService._finish_elevation`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [authority](../modules/authority.md), [identity_service](../modules/identity_service.md), [time](../modules/time.md)

> Elevate the session that started this attempt after a fresh sign-in as its person.

The provider must report when the person signed in (auth_time), and that
time must not be older than the request to elevate; a provider that does
not report it cannot elevate a session.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.internal_authority`
2. `authority.internal_authority`
3. `admin_elevation.refuse_if_rate_limited`
4. `time.as_utc`
5. `time.utc_now`
6. `authority.AuthorityError`
7. `authority.AuthorityError`
8. `authority.internal_authority`
9. `authority.AuthorityError`
10. `admin_elevation.holds_admin_role`
11. `authority.AuthorityError`
12. `authority.AuthorityError`
13. `time.as_utc`
14. `authority.AuthorityError`
15. `admin_elevation.refuse`
16. `authority.internal_authority`
17. `admin_elevation.elevation_ends`
18. `admin_elevation.record`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [authority](../modules/authority.md)
- [identity_service](../modules/identity_service.md)
- [time](../modules/time.md)

## Behavior

Completes a step-up started at `GET /api/auth/elevate`. It consumes the login attempt for this browser, applies the per-person failed-attempt limit, and requires that the attempt's session is still live and is the cookie session completing the callback. It verifies the provider's tokens, requires the identity subject to be the session's own principal (`step_up_identity_mismatch`), the principal to be an enabled human holding the owner or operator role, and the provider to report `auth_time` no older than the elevation request (`step_up_unsupported_provider`, `step_up_not_fresh`). Every refusal except the rate limit is audited and committed before the error. On success the session's `elevated_until` is set to now plus the step-up lifetime, an `admin_elevation_granted` row is written, and no new session is issued.
