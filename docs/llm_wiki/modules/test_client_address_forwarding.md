# test_client_address_forwarding Module

**Path:** `backend/tests/test_client_address_forwarding.py`

## Description

A client cannot choose the address the server records for it.

Every recorded client address (browser sessions, sign-in, intake) comes from
``get_client_ip``. It reads X-Forwarded-For only when the immediate peer is in
TRUSTED_PROXY_IPS, and then from the right, skipping trusted proxies. The
gateways in front of the backend either replace the header (the first hop) or
append the address they received the request from (the stock frontend, which
can sit behind another gateway).

The round-trip tests run the real gateway configurations in nginx with a stub
backend that echoes what it receives, and feed that through ``get_client_ip``.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.services` | `session_service` |
| `app.services.session_service` | `get_client_ip`, `get_current_session` |
| `cryptography` | `x509` |
| `cryptography.hazmat.primitives` | `hashes`, `serialization` |
| `cryptography.hazmat.primitives.asymmetric` | `ec` |
| `cryptography.x509.oid` | `NameOID` |
| `datetime` | `datetime` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `shutil` | `shutil` |
| `starlette.requests` | `Request` |
| `starlette.responses` | `Response` |
| `subprocess` | `subprocess` |
| `time` | `time` |
| `urllib.parse` | `urlsplit` |
| `uuid` | `uuid` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/services/session_service.py"]
    n2["backend/tests/test_client_address_forwarding.py"]
    n3["backend/tests/test_lan_gateway_configuration.py"]
    n4["backend/tests/test_proxy_query_logs.py"]
    n5["backend/tests/test_proxy_reason_headers.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n2
    n4 --> n2
    n5 --> n2
    n5 --> n4
    click n0 "../modules/config.md"
    click n1 "../modules/session_service.md"
    click n2 "../modules/test_client_address_forwarding.md"
    click n3 "../modules/test_lan_gateway_configuration.md"
    click n4 "../modules/test_proxy_query_logs.md"
    click n5 "../modules/test_proxy_reason_headers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_lan_gateway_configuration](../modules/test_lan_gateway_configuration.md) |
| Inbound | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) |
| Inbound | [test_proxy_reason_headers](../modules/test_proxy_reason_headers.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [session_service](../modules/session_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Topology](../entities/Topology.md) | 316 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_request` | `(peer: str \| None, headers: list[tuple[str, str]] = ()) -> Request` | — | — |
| `trust` | `(monkeypatch: pytest.MonkeyPatch)` | `@pytest.fixture` | — |
| `warning_state` | `()` | `@pytest.fixture` | — |
| `session_logger_enabled` | `()` | `@pytest.fixture` | — |
| `test_untrusted_private_proxy_sets_the_warning_once_without_changing_the_address` | *(async)* `(trust, warning_state, session_logger_enabled, caplog: pytest.LogCaptureFixture) -> None` | — | — |
| `test_untrusted_proxy_warning_needs_a_private_untrusted_peer_and_the_header` | *(async)* `(trust, warning_state) -> None` | — | — |
| `test_direct_client_headers_are_ignored` | *(async)* `(trust) -> None` | — | — |
| `test_no_trusted_proxies_means_the_peer_is_the_client` | *(async)* `(trust) -> None` | — | — |
| `test_one_proxy_reports_the_client` | *(async)* `(trust) -> None` | — | — |
| `test_spoofed_entry_left_of_the_appended_address_is_ignored` | *(async)* `(trust) -> None` | — | — |
| `test_spoofed_trusted_looking_entries_cannot_reach_further_left` | *(async)* `(trust) -> None` | — | — |
| `test_two_trusted_proxies_report_the_client_and_drop_its_spoof` | *(async)* `(trust) -> None` | — | — |
| `test_untrusted_middle_hop_is_recorded_instead_of_anything_it_forwarded` | *(async)* `(trust) -> None` | — | — |
| `test_trusted_networks_match_by_cidr` | *(async)* `(trust) -> None` | — | — |
| `test_every_header_line_is_read_and_the_last_one_wins` | *(async)* `(trust) -> None` | — | — |
| `test_malformed_entry_falls_back_to_the_nearest_vouched_address` | *(async)* `(trust) -> None` | — | — |
| `test_chain_of_trusted_proxies_only_reports_the_furthest_one` | *(async)* `(trust) -> None` | — | — |
| `test_real_ip_header_is_used_only_without_forwarded_for` | *(async)* `(trust) -> None` | — | — |
| `test_ipv6_and_ipv4_mapped_addresses` | *(async)* `(trust) -> None` | — | — |
| `test_missing_or_unparseable_peer_is_returned_as_is` | *(async)* `(trust) -> None` | — | — |
| `test_browser_session_records_the_client_not_the_spoof` | *(async)* `(trust, monkeypatch, db_session) -> None` | — | — |
| `_forwarded_for_values` | `(config: str) -> list[str]` | — | — |
| `test_first_hop_gateways_replace_the_client_header` | `() -> None` | — | — |
| `test_frontend_gateway_appends_on_every_backend_route` | `() -> None` | — | — |
| `_docker_available` | `() -> bool` | — | — |
| `_docker` | `(*args: str) -> str` | — | — |
| `_nginx_image` | `() -> str` | — | — |
| `_write_certificate` | `(directory: Path) -> None` | — | — |
| `topology` | `(tmp_path_factory: pytest.TempPathFactory)` | `@pytest.fixture(scope='module')` | — |
| `_recorded` | *(async)* `(peer: str, forwarded_for: str) -> str` | — | — |
| `test_frontend_gateway_as_first_hop_records_the_client` | *(async)* `(topology: Topology, trust) -> None` | `@needs_docker`, `@pytest.mark.allow_network` | — |
| `test_lan_gateway_drops_the_spoof_and_the_client_is_recorded` | *(async)* `(topology: Topology, trust) -> None` | `@needs_docker`, `@pytest.mark.allow_network` | — |
| `test_production_gateway_drops_the_spoof_on_both_backend_paths` | *(async)* `(topology: Topology, trust) -> None` | `@needs_docker`, `@pytest.mark.allow_network` | — |
