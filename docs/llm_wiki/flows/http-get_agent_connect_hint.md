# get_agent_connect_hint

**Entry point:** `get_agent_connect_hint` (`http`)
**Source:** [routers_agent_connect](../modules/routers_agent_connect.md)
**Modules touched:** [config](../modules/config.md), [routers_agent_connect](../modules/routers_agent_connect.md), [schemas_agent_connect](../modules/schemas_agent_connect.md), and 2 more

**Complete modules touched:**

- [config](../modules/config.md)
- [routers_agent_connect](../modules/routers_agent_connect.md)
- [schemas_agent_connect](../modules/schemas_agent_connect.md)
- [schemas_network_access](../modules/schemas_network_access.md)
- [services_network_access](../modules/services_network_access.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_connect_hint
    participant p1 as get_settings
    participant p2 as build_network_access
    participant p3 as _roles
    participant p4 as AgentConnectResponse
    participant p5 as AgentConnectCredential
    participant p6 as AgentConnectAdminRead
    participant p7 as _is_loopback_host
    participant p8 as _is_private_host
    participant p9 as _configured_certificate
    participant p10 as _trust_steps
    participant p11 as _is_ip_literal
    participant p12 as _name_resolution_steps
    participant p13 as read_public_certificate
    participant p14 as Settings
    participant p15 as AgentConnectRole
    participant p16 as NetworkAccess
    participant p17 as NetworkAccessPlatformSteps
    participant p18 as _parse_ip
    participant p19 as NetworkAccessCertificate
    participant p20 as _name_text
    participant p21 as urlsplit
    participant p22 as settings.api_prefix.rstrip
    participant p23 as service.catalog_payload
    participant p24 as (…).strip
    participant p25 as SkillBundleCatalogResponse.model_validate_json
    participant p26 as notes.append
    participant p27 as host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)
    participant p28 as host.strip(…).lower().rstrip (backend/app/services/netw…access.py:_is_private_host)
    p0->>p1: get_settings
    p0->>p2: build_network_access
    p0->>p3: _roles
    p0->>p4: AgentConnectResponse
    p0->>p5: AgentConnectCredential
    p0->>p6: AgentConnectAdminRead
    p2->>p7: _is_loopback_host
    p2->>p8: _is_private_host
    p2->>p9: _configured_certificate
    p2->>p10: _trust_steps
    p2->>p11: _is_ip_literal
    p2->>p12: _name_resolution_steps
    p9->>p13: read_public_certificate
    p1->>p14: Settings
    p3->>p15: AgentConnectRole
    p2->>p16: NetworkAccess
    p10->>p17: NetworkAccessPlatformSteps
    p11->>p18: _parse_ip
    p9->>p19: NetworkAccessCertificate
    p13->>p20: _name_text
    p2-->>p21: urlsplit(raw)
    p0-->>p22: settings.api_prefix.rstrip('/')
    p3-->>p23: service.catalog_payload
    p2-->>p24: (…).strip
    p3-->>p25: SkillBundleCatalogResponse.model_validate_json(payload.content)
    p2-->>p21: urlsplit('')
    p2-->>p26: notes.append('The server does not know its certificate ask the operator for the issuer and SHA-256 fingerprint.')
    p2-->>p26: notes.append('This origin is plain HTTP. Do not send an agent key over it outside a network you fully control.')
    p7-->>p27: host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)('.')
    p8-->>p28: host.strip(…).lower().rstrip (backend/app/services/netw…access.py:_is_private_host)('.')
```

> Call sequence diagram shows 30 of 78 interactions; 48 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 11 (9 omitted); unresolved 8 of 34 (26 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/network_access.py:build_network_access` | 6 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/services/network_access.py:_is_loopback_host` | 11 | - | unresolved | 3 |
| `backend/app/services/network_access.py:_is_loopback_host` | 11 | [backend/app/services/network_access.py](../modules/services_network_access.md) | internal | 1 |
| `backend/app/services/network_access.py:_parse_ip` | 16 | - | unresolved | 1 |
| `backend/app/services/network_access.py:_parse_ip` | 16 | - | external | 3 |
| `backend/app/services/network_access.py:_is_loopback_host` | 11 | - | external | 1 |
| `backend/app/services/network_access.py:_is_private_host` | 23 | - | unresolved | 3 |
| `backend/app/services/network_access.py:_is_private_host` | 23 | [backend/app/services/network_access.py](../modules/services_network_access.md) | internal | 1 |
> Omission summary shows 8 of 20 groups; 12 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 34; effect analysis evaluated: 17, partial: 0, unavailable: 17. Counts include steps omitted from the displayed trace.

Collector observations for 17 source steps with known totals: observed: 82, emitted: 82, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_connect_hint` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `settings.api_prefix.rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentConnectResponse` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `build_network_access` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `urlsplit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `urlsplit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_is_loopback_host` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_connect_hint"]
    s2["2. get_settings"]
    s3["3. Settings"]
    s4["4. settings.api_prefix.rstrip"]
    s5["5. AgentConnectResponse"]
    s6["6. build_network_access"]
    s7["7. get_settings"]
    s8["8. (…).strip"]
    s9["9. urlsplit"]
    s10["10. urlsplit"]
    s11["11. _is_loopback_host"]
    s12["12. host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)"]
    s1 -->|"get_settings(data not statically known)"| s2
    s2 -->|"Settings(data not statically known)"| s3
    s1 -. "settings.api_prefix.rstrip('/')" .-> s4
    s1 -->|"AgentConnectResponse(…)"| s5
    s1 -->|"build_network_access(data not statically known)"| s6
    s6 -->|"get_settings(data not statically known)"| s7
    s6 -. "(…).strip(data not statically known)" .-> s8
    s6 -. "urlsplit(raw)" .-> s9
    s6 -. "urlsplit('')" .-> s10
    s6 -->|"_is_loopback_host(host)"| s11
    s11 -. "host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)('.')" .-> s12
    b0["mutation notes.append"]
    s6 -. "mutation notes.append" .-> b0
    b1["mutation notes.append"]
    s6 -. "mutation notes.append" .-> b1
    click s1 "../modules/routers_agent_connect.md"
    click s2 "../modules/config.md"
    click s3 "../modules/config.md"
    click s5 "../modules/schemas_agent_connect.md"
    click s6 "../modules/services_network_access.md"
    click s7 "../modules/config.md"
    click s11 "../modules/services_network_access.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_connect_hint` | `service: Annotated[AgentSkillBundleService, Depends(get_agent_connect_bundle_service)]` | `KEY_SOURCES`, `MCP_STDIO_KEY_SOURCES`, `DEFAULT_KEY_FILE`, `PROVISIONING`, `ADMIN_READ_SCOPE`, `ADMIN_READ_MCP_TOOLS` | - | `AgentConnectResponse(...)` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `settings.api_prefix.rstrip` | - | - | - | - |
| `AgentConnectResponse` | - | - | - | - |
| `build_network_access` | - | `LOOPBACK_SUMMARY` | - | `NetworkAccess(...)`, `NetworkAccess(...)` |
| `get_settings` | - | - | - | `Settings(...)` |
| `(…).strip` | - | - | - | - |
| `urlsplit` | - | - | - | - |
| `urlsplit` | - | - | - | - |
| `_is_loopback_host` | `host: str` | `_LOOPBACK_NAMES`, `ipaddress` | - | `True`, `False`, `...` |
| `host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_connect_hint | get_settings | 81 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_agent_connect_hint | settings.api_prefix.rstrip | 82 | `settings.api_prefix.rstrip('/')` |
| get_agent_connect_hint | AgentConnectResponse | 83 | `AgentConnectResponse(auth_mode=settings.workchord_auth_mode, api_prefix=..., capabilities_path=..., mcp_http_path=..., skill_discovery_path='/.well-known/workchord-agent-skills.json', network_access=build_network_access(...), credential=AgentConnectCredential(...), roles=_roles(...), provisioning=PROVISIONING, admin_read=AgentConnectAdminRead(...))` |
| get_agent_connect_hint | build_network_access | 89 | `build_network_access(data not statically known)` |
| build_network_access | get_settings | 249 | `get_settings(data not statically known)` |
| build_network_access | (…).strip | 250 | `(settings.public_base_url or '').strip(data not statically known)` |
| build_network_access | urlsplit | 252 | `urlsplit(raw)` |
| build_network_access | urlsplit | 256 | `urlsplit('')` |
| build_network_access | _is_loopback_host | 257 | `_is_loopback_host(host)` |
| _is_loopback_host | host.strip(…).lower().rstrip (backend/app/services/netw…ccess.py:_is_loopback_host) | 54 | `host.strip('[]').lower().rstrip('.')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `notes.append` | `build_network_access` | 274 |
| mutation | `notes.append` | `build_network_access` | 278 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_connect_hint` | `settings.api_prefix.rstrip` | 82 |
| unresolved_call | `build_network_access` | `(settings.public_base_url or '').strip` | 250 |
| external_call | `build_network_access` | `urlsplit` | 252 |
| external_call | `build_network_access` | `urlsplit` | 256 |
| unresolved_call | `_is_loopback_host` | `host.strip('[]').lower().rstrip` | 54 |
| step_limit | `get_agent_connect_hint` | `first 12 steps` | 0 |

## Behavior

Serves `GET /.well-known/workchord/agent-connect.json` without authentication: the `/.well-known/workchord/agent` prefix is public in `enforce_http_authority`. It tells an agent that holds no key where to connect and how an operator gives it one: the auth mode, API prefix, capabilities and MCP paths, the key header, the key sources the role skills read (variables, a key file named by a variable, then the per-role default file), the provisioning steps, and the `admin:read` scope with its MCP read tools.

Its `network_access` section is built only from the configured public origin. A missing, non-HTTP or loopback origin reads `loopback_only`; a private-network host reads `lan` and any other host `public`. It names the origin to use instead of localhost, name-resolution steps for a host name, and for HTTPS the configured certificate (issuer and SHA-256 fingerprint) with per-platform trust steps, or a note to ask the operator when the certificate is unknown; plain HTTP carries a warning not to send an agent key over it outside a network you control. Role names, versions and scopes come from the deployed skill catalog; when the release artifacts are missing or invalid the list is empty and the response still succeeds. The response holds no key, token or instance data and writes nothing.
