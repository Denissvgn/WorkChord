# test_public_origin Module

**Path:** `backend/tests/test_public_origin.py`

## Description

Client-facing links use the configured external origin.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.utils.public_origin` | `configured_public_origin`, `external_server_url` |
| `pytest` | `pytest` |
| `starlette.requests` | `Request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/utils/public_origin.py"]
    n2["backend/tests/test_public_origin.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/config.md"
    click n1 "../modules/public_origin.md"
    click n2 "../modules/test_public_origin.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [public_origin](../modules/public_origin.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_request` | `(host: str = 'workchord.home.arpa:8443', scheme: str = 'http') -> Request` | — | — |
| `public_base_url` | `(monkeypatch: pytest.MonkeyPatch)` | `@pytest.fixture` | — |
| `test_configured_origin_replaces_the_plain_http_request_origin` | `(public_base_url) -> None` | — | — |
| `test_configured_origin_drops_any_path_and_keeps_default_ports_implicit` | `(public_base_url) -> None` | — | — |
| `test_unset_origin_falls_back_to_the_request_origin` | `(public_base_url) -> None` | — | — |
| `test_unusable_origin_is_ignored_rather_than_advertised` | `(public_base_url, value: str) -> None` | `@pytest.mark.parametrize('value', ['workchord.home.arpa', 'ftp://workchord.home.arpa', 'https://user:pw@workchord.home.arpa', 'https://host:notaport'])` | — |
