# me

**Entry point:** `me` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [admin_key_usage](../modules/admin_key_usage.md), [agent_service](../modules/agent_service.md), [app_maintenance](../modules/app_maintenance.md), and 11 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [admin_key_usage](../modules/admin_key_usage.md)
- [agent_service](../modules/agent_service.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [security](../modules/security.md)
- [session_service](../modules/session_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as me
    participant p1 as resolve_http_identity
    participant p2 as current_elevation
    participant p3 as renewable_until
    participant p4 as local_work_profile
    participant p5 as get_settings
    participant p6 as is_workspace_admin
    participant p7 as is_agent_admin_session
    participant p8 as now
    participant p9 as session_lifetimes
    participant p10 as AgentService.authenticate
    participant p11 as IdentityService.actor_context
    participant p12 as admin_api_key_is_valid
    participant p13 as record_admin_key_use
    participant p14 as _get_session_by_token
    participant p15 as _agent_admin_session_context
    participant p16 as local_request_integrity
    participant p17 as require_identity_writes
    participant p18 as admin_key_use_due
    participant p19 as IdentityService.context
    participant p20 as AgentService._runtime_instance_refused
    participant p21 as commit_or_flush
    participant p22 as as_utc
    participant p23 as internal_authority
    participant p24 as IdentityService
    participant p25 as AgentService
    participant p26 as same_secret
    participant p27 as AuthorityError
    participant p28 as Authority
    participant p29 as bool (backend/app/routers/identity.py:me)
    participant p30 as db.get (backend/app/routers/identity.py:me)
    p0->>p1: resolve_http_identity
    p0->>p2: current_elevation
    p0->>p3: renewable_until
    p0->>p4: local_work_profile
    p0->>p5: get_settings
    p0->>p6: is_workspace_admin
    p0->>p7: is_agent_admin_session
    p2->>p8: now
    p3->>p9: session_lifetimes
    p1->>p10: AgentService.authenticate
    p1->>p11: IdentityService.actor_context
    p1->>p12: admin_api_key_is_valid
    p1->>p13: record_admin_key_use
    p1->>p14: _get_session_by_token
    p1->>p15: _agent_admin_session_context
    p1->>p16: local_request_integrity
    p11->>p17: require_identity_writes
    p13->>p18: admin_key_use_due
    p11->>p19: IdentityService.context
    p10->>p20: AgentService._runtime_instance_refused
    p10->>p21: commit_or_flush
    p2->>p22: as_utc
    p4->>p23: internal_authority
    p1->>p24: IdentityService
    p1->>p25: AgentService
    p1->>p26: same_secret
    p1->>p27: AuthorityError
    p1->>p28: Authority
    p0-->>p29: bool (backend/app/routers/identity.py:me)(...)
    p0-->>p30: db.get (backend/app/routers/identity.py:me)(UserSession, authority.session_id)
```

> Call sequence diagram shows 30 of 194 interactions; 164 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 32 (31 omitted); unresolved 1 of 81 (80 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/config.py:get_settings` | 3 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | - | unresolved | 29 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/authority.py](../modules/authority.md) | internal | 16 |
| `backend/app/authority.py:internal_authority` | 9 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:AgentService.authenticate` | 11 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:hash_api_key` | 12 | - | unresolved | 2 |
| `backend/app/services/agent_service.py:hash_api_key` | 12 | - | external | 1 |
> Omission summary shows 8 of 69 groups; 61 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 82; effect analysis evaluated: 56, partial: 1, unavailable: 25. Counts include steps omitted from the displayed trace.

Collector observations for 57 source steps with known totals: observed: 214, emitted: 212, omitted: 2. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `me` | `available` | `partial` | `available` | `20` | `18` | `2` |
| `resolve_http_identity` | `available` | `evaluated` | `available` | `16` | `16` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentService.authenticate` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `hash_api_key` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. me"]
    s2["2. resolve_http_identity"]
    s3["3. get_settings"]
    s4["4. Settings"]
    s5["5. IdentityService"]
    s6["6. request.headers.get (backend/app/http_authority.py:resolve_http_identity)"]
    s7["7. request.headers.get (backend/app/http_authority.py:resolve_http_identity)"]
    s8["8. request.headers.get (backend/app/http_authority.py:resolve_http_identity)"]
    s9["9. internal_authority"]
    s10["10. db.info.get"]
    s11["11. AgentService.authenticate"]
    s12["12. hash_api_key"]
    s1 -->|"resolve_http_identity(request, db)"| s2
    s2 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s2 -->|"IdentityService(db)"| s5
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('X-Agent-API-Key')" .-> s6
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('X-Admin-API-Key')" .-> s7
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('Authorization')" .-> s8
    s2 -->|"internal_authority(db)"| s9
    s9 -. "db.info.get('authority_internal', False)" .-> s10
    s2 -->|"AgentService.authenticate(agent_key, touch=False)"| s11
    s11 -->|"hash_api_key(api_key)"| s12
    b0["mutation result.update"]
    s1 -. "mutation result.update" .-> b0
    b1["mutation contexts.append"]
    s2 -. "mutation contexts.append" .-> b1
    b2["mutation contexts.append"]
    s2 -. "mutation contexts.append" .-> b2
    b3["mutation contexts.append"]
    s2 -. "mutation contexts.append" .-> b3
    b4["mutation tokens.append"]
    s2 -. "mutation tokens.append" .-> b4
    b5["mutation tokens.append"]
    s2 -. "mutation tokens.append" .-> b5
    b6["mutation contexts.append"]
    s2 -. "mutation contexts.append" .-> b6
    b7["mutation contexts.append"]
    s2 -. "mutation contexts.append" .-> b7
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/config.md"
    click s4 "../modules/config.md"
    click s5 "../modules/identity_service.md"
    click s9 "../modules/authority.md"
    click s11 "../modules/agent_service.md"
    click s12 "../modules/agent_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `me` | `request: Request`, `response: Response`, `db: Database` | `AuthorityError`, `SERVER_FEATURES`, `UserSession`, `Principal`, `UserSession` | `response.headers[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]` | `result` |
| `resolve_http_identity` | `request`, `db` | `WorkspaceAuthorityState`, `Principal`, `WorkspaceAuthorityState`, `Principal`, `Principal` | - | `authority` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `IdentityService` | - | - | - | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `AgentService.authenticate` | `api_key: str`, `touch: bool` | `AgentActor`, `AgentActor`, `self.db` | `actor.last_seen_at` | `actor` |
| `hash_api_key` | `api_key: str` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| me | resolve_http_identity | 166 | `resolve_http_identity(request, db)` |
| resolve_http_identity | get_settings | 243 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| resolve_http_identity | IdentityService | 245 | `IdentityService(db)` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 246 | `request.headers.get('X-Agent-API-Key')` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 247 | `request.headers.get('X-Admin-API-Key')` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 248 | `request.headers.get('Authorization')` |
| resolve_http_identity | internal_authority | 249 | `internal_authority(db)` |
| internal_authority | db.info.get | 134 | `db.info.get('authority_internal', False)` |
| resolve_http_identity | AgentService.authenticate | 252 | `AgentService(db).authenticate(agent_key, touch=False)` |
| AgentService.authenticate | hash_api_key | 195 | `hash_api_key(api_key)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `result.update` | `me` | 197 |
| mutation | `contexts.append` | `resolve_http_identity` | 263 |
| mutation | `contexts.append` | `resolve_http_identity` | 265 |
| mutation | `contexts.append` | `resolve_http_identity` | 277 |
| mutation | `tokens.append` | `resolve_http_identity` | 289 |
| mutation | `tokens.append` | `resolve_http_identity` | 298 |
| mutation | `contexts.append` | `resolve_http_identity` | 308 |
| mutation | `contexts.append` | `resolve_http_identity` | 313 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 246 |
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 247 |
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 248 |
| unresolved_call | `internal_authority` | `db.info.get` | 134 |
| step_limit | `me` | `first 12 steps` | 0 |

## Behavior

Reports the access mode, whether identity is configured, the resolved principal and memberships, the linked or locally chosen work profile, and for any session its access level. Authentication errors other than conflicting credentials are reported in `authentication_error` without failing the request. It always lists the server's `features`, so a client without a credential can choose which reads and pairing to use.

`admin` is true for a workspace admin. For an admin session `elevated_until` shows a live step-up elevation, and a trusted-local session confirmed with a local admin code reports `local_admin_confirmed` and receives its CSRF token. An observer also receives its client label, expiry and `renewable_until`; an agent's read-only admin session is reported in `agent_admin_session` with its actor and expiry and `renewable: false`. The response is `no-store`.
