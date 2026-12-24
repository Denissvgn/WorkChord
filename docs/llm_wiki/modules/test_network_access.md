# test_network_access Module

**Path:** `backend/tests/test_network_access.py`

## Description

The generated network-access section follows the configured public origin only.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.routers` | `agent_connect` |
| `app.schemas.agent_team_setup` | `AgentTeamRuntimeHandoff`, `ensure_agent_team_secret_free` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService` |
| `app.services.network_access` | `build_network_access` |
| `cryptography` | `x509` |
| `cryptography.hazmat.primitives` | `hashes`, `serialization` |
| `cryptography.hazmat.primitives.asymmetric` | `ec` |
| `cryptography.x509.oid` | `NameOID` |
| `datetime` | `dt` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/app/routers/agent_connect.py"]
    n3["backend/app/schemas/agent_team_setup.py"]
    n4["backend/app/services/agent_skill_bundle_service.py"]
    n5["backend/app/services/network_access.py"]
    n6["backend/tests/test_network_access.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/routers_agent_connect.md"
    click n3 "../modules/agent_team_setup.md"
    click n4 "../modules/agent_skill_bundle_service.md"
    click n5 "../modules/services_network_access.md"
    click n6 "../modules/test_network_access.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [routers_agent_connect](../modules/routers_agent_connect.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) |
| Outbound | [services_network_access](../modules/services_network_access.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_certificate_pem` | `(tmp_path: Path, *, with_key: bool = False) -> tuple[Path, str]` | — | — |
| `_configure` | `(monkeypatch: pytest.MonkeyPatch, **values: str) -> None` | — | — |
| `test_without_a_lan_origin_the_section_says_loopback_only` | `(monkeypatch: pytest.MonkeyPatch, origin: str) -> None` | `@pytest.mark.parametrize('origin', ['', 'http://127.0.0.1:8480', 'https://localhost:8443', 'http://[::1]:8480', 'not a url', 'http://127.1:8480', 'http://127.255.0.9', 'http://0.0.0.0:8480', 'http://[::]:8480', 'http://[::ffff:127.0.0.1]:8480'])` | — |
| `test_private_origins_are_lan` | `(monkeypatch: pytest.MonkeyPatch, origin: str) -> None` | `@pytest.mark.parametrize('origin', ['https://workchord.home.arpa:8443', 'https://workchord.lan', 'https://box.local:8443', 'https://wc.internal', 'https://workchord', 'https://10.1.2.3:8443', 'https://192.0.2.10', 'https://172.20.0.5', 'https://100.64.1.1', 'https://[fd12:3456::1]:8443'])` | — |
| `test_public_origin_gets_neutral_text_and_conditional_trust` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_python_trust_builds_a_combined_bundle_and_fingerprint_has_both_forms` | `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None` | — | — |
| `test_lan_origin_lists_url_certificate_and_per_os_steps` | `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None` | — | — |
| `test_configured_fingerprint_is_normalised_and_used_without_a_file` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_a_file_that_holds_a_private_key_is_ignored_and_never_published` | `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None` | — | — |
| `test_unreadable_certificate_path_falls_back_without_error` | `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None` | — | — |
| `test_ip_literal_origin_has_no_name_resolution_steps` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_http_origin_has_no_trust_steps_and_warns` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_handoff_accepts_the_section_as_secret_free` | `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None` | — | — |
| `test_agent_connect_document_carries_the_section` | *(async)* `(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, lan: bool) -> None` | `@pytest.mark.asyncio`, `@pytest.mark.parametrize('lan', [False, True])` | — |
