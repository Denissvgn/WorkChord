# test_lan_gateway_configuration Module

**Path:** `backend/tests/test_lan_gateway_configuration.py`

## Description

Contracts for the optional private-network HTTPS gateway.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `ipaddress` | `ipaddress` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `tests.test_client_address_forwarding` | `SERVER_NAME`, `_docker`, `_docker_available`, `_nginx_image`, `_write_certificate` |
| `time` | `time` |
| `uuid` | `uuid` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/test_client_address_forwarding.py"]
    n1["backend/tests/test_lan_gateway_configuration.py"]
    n1 --> n0
    click n0 "../modules/test_client_address_forwarding.md"
    click n1 "../modules/test_lan_gateway_configuration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_compose` | `() -> dict` | — | — |
| `_gateway` | `() -> dict` | — | — |
| `_template` | `() -> str` | — | — |
| `_env_example` | `() -> dict[str, str]` | — | — |
| `test_gateway_is_a_separate_project_without_application_storage_or_networks` | `() -> None` | — | — |
| `test_gateway_publishes_one_required_address_and_port_only` | `() -> None` | — | — |
| `test_gateway_uses_the_pinned_production_proxy_image_and_least_privilege` | `() -> None` | — | — |
| `test_template_substitutes_only_variables_the_compose_file_provides` | `() -> None` | — | — |
| `test_template_admits_one_network_and_forwards_canonical_host_and_scheme` | `() -> None` | — | — |
| `_location` | `(template: str, selector: str) -> str` | — | — |
| `test_dex_location_forwards_the_issuer_path_only_when_an_upstream_is_set` | `() -> None` | — | — |
| `_uncommented` | `(path: str) -> str` | — | — |
| `_log_formats` | `(config: str) -> dict[str, str]` | — | — |
| `test_logs_cannot_write_the_query_of_a_sign_in_request` | `(path: str) -> None` | `@pytest.mark.parametrize('path', SIGN_IN_GATEWAYS)` | — |
| `test_query_check_catches_formats_that_keep_the_query` | `() -> None` | — | — |
| `test_env_example_covers_every_required_setting_with_placeholders_only` | `() -> None` | — | — |
| `test_compose_renders_with_the_example_and_refuses_missing_settings` | `(tmp_path: Path) -> None` | — | — |
| `test_runbook_puts_the_host_firewall_before_the_first_start` | `() -> None` | — | — |
| `test_template_adds_no_location_that_could_shadow_discovery_or_deep_links` | `() -> None` | — | — |
| `test_stock_frontend_gateway_routes_discovery_before_the_app_shell` | `() -> None` | — | — |
| `test_runbook_names_the_public_origin_next_to_the_host_and_origin_allowlists` | `() -> None` | — | — |
| `test_sign_in_runbook_routes_dex_through_the_gateway_without_a_hand_edit` | `() -> None` | — | — |
| `_rendered_environment` | `(env_file: Path) -> dict[str, str]` | — | The gateway environment exactly as Compose passes it to the container. |
| `dex_gateways` | `(tmp_path_factory: pytest.TempPathFactory)` | `@pytest.fixture(scope='module')` | — |
| `_seen` | `(body: str) -> dict[str, str]` | — | — |
| `test_gateway_forwards_the_dex_issuer_path_with_canonical_host_and_scheme` | `(dex_gateways) -> None` | `@pytest.mark.allow_network` | — |
| `test_gateway_without_a_dex_upstream_answers_404_on_the_issuer_path` | `(dex_gateways) -> None` | `@pytest.mark.allow_network` | — |
| `test_gateway_starts_and_serves_the_app_while_dex_cannot_be_resolved` | `(dex_gateways) -> None` | `@pytest.mark.allow_network` | — |
