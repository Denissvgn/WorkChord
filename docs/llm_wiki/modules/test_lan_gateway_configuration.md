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
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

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
| `test_env_example_covers_every_required_setting_with_placeholders_only` | `() -> None` | — | — |
| `test_compose_renders_with_the_example_and_refuses_missing_settings` | `(tmp_path: Path) -> None` | — | — |
| `test_runbook_puts_the_host_firewall_before_the_first_start` | `() -> None` | — | — |
| `test_template_adds_no_location_that_could_shadow_discovery_or_deep_links` | `() -> None` | — | — |
| `test_stock_frontend_gateway_routes_discovery_before_the_app_shell` | `() -> None` | — | — |
| `test_runbook_names_the_public_origin_next_to_the_host_and_origin_allowlists` | `() -> None` | — | — |
