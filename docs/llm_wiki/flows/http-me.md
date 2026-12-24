# me

**Entry point:** `me` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [admin_key_usage](../modules/admin_key_usage.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), and 18 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [admin_key_usage](../modules/admin_key_usage.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [app_project_access](../modules/app_project_access.md)
- [command_reason](../modules/command_reason.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [models_identity](../modules/models_identity.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [routers_identity](../modules/routers_identity.md)
- [security](../modules/security.md)
- [session_service](../modules/session_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [time](../modules/time.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as me
    participant p1 as resolve_http_identity
    participant p2 as resolve_runtime_ui_language
    participant p3 as current_elevation
    participant p4 as renewable_until
    participant p5 as local_work_profile
    participant p6 as project_access_notice
    participant p7 as get_settings
    participant p8 as is_workspace_admin
    participant p9 as is_agent_admin_session
    participant p10 as with_next_step
    participant p11 as RuntimeSettingsService.get_app_settings
    participant p12 as now
    participant p13 as session_lifetimes
    participant p14 as AgentService.authenticate
    participant p15 as IdentityService.actor_context
    participant p16 as admin_api_key_is_valid
    participant p17 as record_admin_key_use
    participant p18 as _get_session_by_token
    participant p19 as _agent_admin_session_context
    participant p20 as request_integrity_reason
    participant p21 as request_integrity_refusal
    participant p22 as local_request_integrity
    participant p23 as decode_command_reason
    participant p24 as RuntimeSettingsService.resolve
    participant p25 as next_step_for
    participant p26 as authenticate_pm_harness
    participant p27 as _printable
    participant p28 as admin_key_use_due
    participant p29 as bool
    participant p30 as db.get (backend/app/routers/identity.py:me)
    p0->>p1: resolve_http_identity
    p0->>p2: resolve_runtime_ui_language
    p0->>p3: current_elevation
    p0->>p4: renewable_until
    p0->>p5: local_work_profile
    p0->>p6: project_access_notice
    p0->>p7: get_settings
    p0->>p8: is_workspace_admin
    p0->>p9: is_agent_admin_session
    p6->>p10: with_next_step
    p2->>p11: RuntimeSettingsService.get_app_settings
    p3->>p12: now
    p4->>p13: session_lifetimes
    p1->>p14: AgentService.authenticate
    p1->>p15: IdentityService.actor_context
    p1->>p16: admin_api_key_is_valid
    p1->>p17: record_admin_key_use
    p1->>p18: _get_session_by_token
    p1->>p19: _agent_admin_session_context
    p1->>p20: request_integrity_reason
    p1->>p21: request_integrity_refusal
    p1->>p22: local_request_integrity
    p1->>p23: decode_command_reason
    p11->>p24: RuntimeSettingsService.resolve
    p10->>p25: next_step_for
    p14->>p26: authenticate_pm_harness
    p23->>p27: _printable
    p17->>p28: admin_key_use_due
    p0-->>p29: bool(...)
    p0-->>p30: db.get (backend/app/routers/identity.py:me)(UserSession, authority.session_id)
```

> Call sequence diagram shows 30 of 328 interactions; 298 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 58 (57 omitted); unresolved 1 of 121 (120 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/config.py:get_settings` | 3 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/services/identity_service.py](../modules/identity_service.md) | internal | 3 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | - | unresolved | 32 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/services/pm_harness_service.py](../modules/pm_harness_service.md) | internal | 1 |
| `backend/app/services/pm_harness_service.py:is_pm_harness_credential` | 11 | - | unresolved | 1 |
| `backend/app/http_authority.py:resolve_http_identity` | 2 | [backend/app/security.py](../modules/security.md) | internal | 2 |
| `backend/app/security.py:same_secret` | 13 | - | external | 1 |
> Omission summary shows 8 of 122 groups; 114 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 150; effect analysis evaluated: 98, partial: 2, unavailable: 50. Counts include steps omitted from the displayed trace.

Collector observations for 100 source steps with known totals: observed: 398, emitted: 393, omitted: 5. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `me` | `available` | `partial` | `available` | `23` | `19` | `4` |
| `resolve_http_identity` | `available` | `partial` | `available` | `20` | `19` | `1` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authorization.partition` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scheme.lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `is_pm_harness_credential` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `value.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s9["9. authorization.partition"]
    s10["10. scheme.lower"]
    s11["11. is_pm_harness_credential"]
    s12["12. value.startswith"]
    s1 -->|"resolve_http_identity(request, db)"| s2
    s2 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s2 -->|"IdentityService(db)"| s5
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('X-Agent-API-Key')" .-> s6
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('X-Admin-API-Key')" .-> s7
    s2 -. "request.headers.get (backend/app/http_authority.py:resolve_http_identity)('Authorization')" .-> s8
    s2 -. "authorization.partition(' ')" .-> s9
    s2 -. "scheme.lower(data not statically known)" .-> s10
    s2 -->|"is_pm_harness_credential(bearer)"| s11
    s11 -. "value.startswith((...))" .-> s12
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
    click s11 "../modules/pm_harness_service.md"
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
| `me` | `request: Request`, `response: Response`, `db: Database` | `AuthorityError`, `SERVER_FEATURES`, `UserSession`, `Principal`, `UserSession`, `NO_PROJECT_MEMBERSHIP` | `response.headers[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]`, `result[...]` | `result` |
| `resolve_http_identity` | `request`, `db`, `observe` | `WorkspaceAuthorityState`, `Principal`, `WorkspaceAuthorityState`, `Principal`, `Principal`, `MalformedCommandReason` | `db.info[...]` | `authority` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `IdentityService` | `db` | - | `self.db` | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `request.headers.get (backend/app/http_authority.py:resolve_http_identity)` | - | - | - | - |
| `authorization.partition` | - | - | - | - |
| `scheme.lower` | - | - | - | - |
| `is_pm_harness_credential` | `value: str` | `INSTALLATION_PREFIX`, `SESSION_PREFIX` | - | `value.startswith(...)` |
| `value.startswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| me | resolve_http_identity | 169 | `resolve_http_identity(request, db)` |
| resolve_http_identity | get_settings | 308 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| resolve_http_identity | IdentityService | 310 | `IdentityService(db)` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 311 | `request.headers.get('X-Agent-API-Key')` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 312 | `request.headers.get('X-Admin-API-Key')` |
| resolve_http_identity | request.headers.get (backend/app/http_authority.py:resolve_http_identity) | 313 | `request.headers.get('Authorization')` |
| resolve_http_identity | authorization.partition | 316 | `authorization.partition(' ')` |
| resolve_http_identity | scheme.lower | 317 | `scheme.lower(data not statically known)` |
| resolve_http_identity | is_pm_harness_credential | 317 | `is_pm_harness_credential(bearer)` |
| is_pm_harness_credential | value.startswith | 37 | `value.startswith((...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `result.update` | `me` | 202 |
| mutation | `contexts.append` | `resolve_http_identity` | 335 |
| mutation | `contexts.append` | `resolve_http_identity` | 337 |
| mutation | `contexts.append` | `resolve_http_identity` | 350 |
| mutation | `tokens.append` | `resolve_http_identity` | 362 |
| mutation | `tokens.append` | `resolve_http_identity` | 371 |
| mutation | `contexts.append` | `resolve_http_identity` | 381 |
| mutation | `contexts.append` | `resolve_http_identity` | 386 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 311 |
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 312 |
| unresolved_call | `resolve_http_identity` | `request.headers.get` | 313 |
| unresolved_call | `resolve_http_identity` | `authorization.partition` | 316 |
| unresolved_call | `resolve_http_identity` | `scheme.lower` | 317 |
| unresolved_call | `is_pm_harness_credential` | `value.startswith` | 37 |
| step_limit | `me` | `first 12 steps` | 0 |
| truncated_flow | `me` | `depth limit` | 0 |

## Behavior

Reports the access mode, the resolved principal and memberships, and for any session its access level. An observer also receives its client label, expiry and `renewable_until`. Authentication errors other than conflicting credentials are reported without failing the request. It always lists the server's `features`, so a client without a credential can choose which reads and pairing to use.
