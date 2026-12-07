# IdentityService

**Location:** `backend/app/services/identity_service.py:204`
**Kind:** Class
**Bases:** —
**Module:** [identity_service](../modules/identity_service.md)

## Description

_Auto-generated from `IdentityService` in `backend/app/services/identity_service.py`._

OIDC authorization-code sign-in verifies PKCE, browser-bound state, nonce, RS256 signature, issuer, audience, expiry and token bindings before mapping the stable issuer/subject. Sessions are opaque and revocable. Renewal issues a successor at the same access level and original sign-in time, capped by the absolute renewal limit for that level, and can rotate the source. Guest ownership transfer requires token proof or reasoned operator recovery, preserves original attribution, and rotates share links. Bounded retention anonymizes expired metadata while retaining referenced identity rows.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `context` | *(async)* `(principal: Principal, *, actor = None, session = None, source = 'rest')` | — | — |
| `actor_context` | *(async)* `(actor, *, source = 'rest')` | — | — |
| `begin_login` | *(async)* `(return_path = '/', *, elevate_session_id = None)` | `@atomic_command` | Start sign-in, or, with a session, a fresh re-authentication that elevates it. |
| `finish_login` | *(async)* `(code, state, browser, *, ip_address, user_agent, session_token = None)` | `@atomic_command` | Complete sign-in and issue a session; or complete an elevation and return no session. |
| `_consume_attempt` | *(async)* `(attempt, browser)` | — | — |
| `_verified_claims` | *(async)* `(attempt, code)` | — | — |
| `_finish_elevation` | *(async)* `(attempt, code, browser, session_token)` | — | Elevate the session that started this attempt after a fresh sign-in as its person. |
| `issue_session` | *(async)* `(principal_id, ip_address, user_agent, *, access = 'full', client_label = None, authenticated_at = None)` | — | Issue a session; a renewal passes the original sign-in time so its cap still applies. |
| `issue_agent_admin_session` | *(async)* `(authority, ip_address, user_agent)` | `@atomic_command` | Exchange an agent key holding admin:read for a short read-only browser session. |
| `renew_session` | *(async)* `(source_id, ip_address, user_agent, *, rotate)` | `@atomic_command` | Issue a successor at the same access level and sign-in time; optionally end the source. |
| `transfer_guest` | *(async)* `(raw_token, principal_id, *, operator_reason = None, guest_id = None)` | `@atomic_command` | — |
| `cleanup_sessions` | *(async)* `(*, limit = 100)` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IdentityService (backend/app/services/identity_service.py)"]
    n1["resolve_http_identity (backend/app/http_authority.py)"]
    n2["_admin_read_context (backend/app/mcp_server.py)"]
    n3["_agent_context (backend/app/mcp_server.py)"]
    n4["agent_admin_session (backend/app/routers/identity.py)"]
    n5["callback (backend/app/routers/identity.py)"]
    n6["cleanup (backend/app/routers/identity.py)"]
    n7["elevate (backend/app/routers/identity.py)"]
    n8["login (backend/app/routers/identity.py)"]
    n9["native_token (backend/app/routers/identity.py)"]
    n10["transfer_guest (backend/app/routers/identity.py)"]
    n11["AgentWorkService._rework_worker_blocker (backend/app/services/agent_work_service.py)"]
    n12["DiscussionService.recipient_authorized (backend/app/services/discussion_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/identity_service.md"
    click n1 "../modules/http_authority.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/mcp_server.md"
    click n4 "../modules/routers_identity.md"
    click n5 "../modules/routers_identity.md"
    click n6 "../modules/routers_identity.md"
    click n7 "../modules/routers_identity.md"
    click n8 "../modules/routers_identity.md"
    click n9 "../modules/routers_identity.md"
    click n10 "../modules/routers_identity.md"
    click n11 "../modules/agent_work_service.md"
    click n12 "../modules/discussion_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [identity_service](../modules/identity_service.md) | 13 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resolve_http_identity` | call | [http_authority](../modules/http_authority.md) | 1 |
| `_admin_read_context` | call | [mcp_server](../modules/mcp_server.md) | 1 |
| `_agent_context` | call | [mcp_server](../modules/mcp_server.md) | 1 |
| `agent_admin_session` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `callback` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `cleanup` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `elevate` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `login` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `native_token` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `transfer_guest` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `AgentWorkService._rework_worker_blocker` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `DiscussionService.recipient_authorized` | call | [discussion_service](../modules/discussion_service.md) | 1 |

> References: showing 12 of 46 logical references; 34 omitted by the 12-row generated summary limit.
