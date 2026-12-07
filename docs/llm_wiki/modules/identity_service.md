# identity_service Module

**Path:** `backend/app/services/identity_service.py`

## Description

Trusted OIDC sign-in and durable principal/session lifecycle.

OIDC authorization-code sign-in verifies PKCE, browser-bound state, nonce, RS256 signature, issuer, audience, expiry and token bindings before mapping the stable issuer/subject. Sessions are opaque and revocable. Renewal issues a successor at the same access level and original sign-in time, capped by the absolute renewal limit for that level, and can rotate the source. Guest ownership transfer requires token proof or reasoned operator recovery, preserves original attribution, and rotates share links. Bounded retention anonymizes expired metadata while retaining referenced identity rows.

An agent principal retains the actor’s explicit profile binding. Principal account disablement is independent of actor runtime activation; a restricted acknowledgement cannot revive an explicitly disabled principal.

A workspace admin's session can be elevated for sensitive admin writes by a fresh re-authentication: the login attempt is bound to that session and sent with `prompt=login` and `max_age=0`, and the callback elevates the same session only when the provider confirms the session's own subject, the person still holds the owner or operator role, and the reported `auth_time` is not older than the request. Elevation lasts a fixed step-up lifetime and issues no new session. An agent key holding `admin:read` can be exchanged for a short read-only admin browser session that is audited and never renewed.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError`, `internal_authority`, `require_operator` |
| `app.commands` | `atomic_command`, `commit_or_flush` |
| `app.config` | `get_settings` |
| `app.maintenance` | `MaintenanceModeError` |
| `app.models.identity` | `LOCAL_PROFILE_ISSUER`, `Principal`, `IdentitySubject`, `WorkspaceMembership`, `WorkspaceAuthorityState`, `ProjectMembership`, `PrincipalProfileLink`, `OIDCLoginAttempt`, `OwnershipTransfer`, `CommandAudit` |
| `app.models.plan_share` | `PlanShare` |
| `app.models.saved_view` | `SavedView` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.services` | `admin_elevation` |
| `app.utils.time` | `utc_now`, `as_utc` |
| `base64` | `base64` |
| `dataclasses` | `replace` |
| `datetime` | `timedelta` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `jwt` | `jwt` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select`, `update`, `or_`, `and_` |
| `sqlalchemy.exc` | `IntegrityError` |
| `urllib.parse` | `urlencode`, `urlsplit`, `unquote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/identity_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/identity_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (66) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 0 |

> All 77 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [IdentityService](../entities/IdentityService.md) | 204 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `digest` | `(value: str) -> str` | — | — |
| `require_identity_writes` | `()` | — | — |
| `session_lifetimes` | `(access)` | — | (lifetime of one session, absolute renewal cap from sign-in) for an access level. |
| `renewable_until` | `(session)` | — | The last moment renewal can carry this session to; then sign in or pair again. |
| `session_grant` | `(session, raw)` | — | — |
| `local_work_profile` | *(async)* `(db, profile_id)` | — | Return a person profile a local session may work as, or None. |
| `acting_principal_id` | *(async)* `(db, *, create = True)` | — | The principal a command is recorded under. |
| `safe_return_path` | `(value: str) -> str` | — | — |
| `oidc_url` | `(value: str) -> str` | — | — |
| `provider_json` | *(async)* `(client: httpx.AsyncClient, method, url, **kwargs)` | — | — |
| `provider_configuration` | *(async)* `(client)` | — | — |
| `validate_id_token` | `(token, jwks, nonce, *, access_token = None, code = None)` | — | — |
| `bind_verified_system` | *(async)* `(db, *, source, reason)` | — | Bind an integration only after its server-owned credential has been verified. |
| `initialize_control_plane` | *(async)* `(db)` | — | Seed the control-plane principal during explicit post-migration repair, never schema-only bootstrap. |
