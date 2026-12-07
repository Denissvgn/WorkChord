# network_access Module

**Path:** `backend/app/services/network_access.py`

## Description

Build the generated "Network access" section from the configured public origin.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.schemas.network_access` | `FINGERPRINT_PATTERN`, `NetworkAccess`, `NetworkAccessCertificate`, `NetworkAccessPlatformSteps` |
| `cryptography` | `x509` |
| `cryptography.hazmat.primitives` | `serialization` |
| `cryptography.x509.oid` | `NameOID` |
| `hashlib` | `hashlib` |
| `ipaddress` | `ipaddress` |
| `pathlib` | `Path` |
| `re` | `re` |
| `socket` | `socket` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/routers/agent_connect.py"]
    n2["backend/app/schemas/network_access.py"]
    n3["backend/app/services/agent_team_setup_service.py"]
    n4["backend/app/services/network_access.py"]
    n5["backend/tests/test_network_access.py"]
    n1 --> n0
    n1 --> n4
    n3 --> n0
    n3 --> n4
    n4 --> n0
    n4 --> n2
    n5 --> n0
    n5 --> n1
    n5 --> n4
    click n0 "../modules/config.md"
    click n1 "../modules/routers_agent_connect.md"
    click n2 "../modules/schemas_network_access.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/services_network_access.md"
    click n5 "../modules/test_network_access.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_agent_connect](../modules/routers_agent_connect.md) |
| Inbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Inbound | [test_network_access](../modules/test_network_access.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [schemas_network_access](../modules/schemas_network_access.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_parse_ip` | `(host: str) -> ipaddress.IPv4Address \| ipaddress.IPv6Address \| None` | — | — |
| `_is_loopback_host` | `(host: str) -> bool` | — | Loopback and unspecified addresses name this machine, never a remote server. |
| `_is_ip_literal` | `(host: str) -> bool` | — | — |
| `_is_private_host` | `(host: str) -> bool` | — | True for a name or address that only a private network can resolve or route. |
| `_name_text` | `(name: x509.Name) -> str \| None` | — | — |
| `read_public_certificate` | `(path: str) -> NetworkAccessCertificate \| None` | — | Read facts from the first public certificate in a PEM file. |
| `_configured_certificate` | `(path: str, fingerprint: str) -> NetworkAccessCertificate \| None` | — | — |
| `_name_resolution_steps` | `(host: str, *, private: bool) -> list[NetworkAccessPlatformSteps]` | — | — |
| `_trust_steps` | `(origin: str, host: str, port: int \| None, certificate: NetworkAccessCertificate \| None) -> list[NetworkAccessPlatformSteps]` | — | — |
| `build_network_access` | `() -> NetworkAccess` | — | Describe how a remote host reaches this server, from the configured public origin only. |
