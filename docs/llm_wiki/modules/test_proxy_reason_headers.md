# test_proxy_reason_headers Module

**Path:** `backend/tests/test_proxy_reason_headers.py`

## Description

The bundled proxies take the header line of the longest reason.

2000 characters that take four bytes each become about 10 700 bytes of base64url, more than the 8 KB that nginx takes
for a header line unless it is told otherwise. Each configuration says ``large_client_header_buffers 4 16k`` outside
its server blocks, so that the default server of an address takes such a line too. The reading check looks for the
line; the runtime check sends one through each configuration, by its server name, in the pinned nginx image.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `base64` | `base64` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `tests.test_client_address_forwarding` | `FRONTEND_CONF`, `LAN_TEMPLATE`, `PRODUCTION_TEMPLATE`, `SERVER_NAME`, `_docker`, `_nginx_image`, `_write_certificate`, `needs_docker` |
| `tests.test_proxy_query_logs` | `parse` |
| `time` | `time` |
| `uuid` | `uuid` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/test_client_address_forwarding.py"]
    n1["backend/tests/test_proxy_query_logs.py"]
    n2["backend/tests/test_proxy_reason_headers.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/test_client_address_forwarding.md"
    click n1 "../modules/test_proxy_query_logs.md"
    click n2 "../modules/test_proxy_reason_headers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) |
| Outbound | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_each_configuration_widens_the_header_buffers_outside_its_servers` | `(configuration: Path)` | `@pytest.mark.parametrize('configuration', CONFIGURATIONS, ids=[path.name for path in CONFIGURATIONS])` | — |
| `proxies` | `(tmp_path_factory: pytest.TempPathFactory)` | `@pytest.fixture(scope='module')` | The three configurations in front of a stand-in backend, and a client, on one network. |
| `_send` | `(names: dict[str, str], addresses: dict[str, str], role: str, value: str) -> str` | — | Send the reason headers to one proxy by its server name; return what the backend received. |
| `test_the_longest_reason_reaches_the_backend` | `(proxies, role)` | `@needs_docker`, `@pytest.mark.allow_network`, `@pytest.mark.parametrize('role', ['frontend', 'lan', 'production'])` | — |
