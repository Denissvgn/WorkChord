# test_support_authority Module

**Path:** `backend/tests/test_support_authority.py`

## Description

The test authority helper sends requests as a real Authority and leaves credential requests to the real resolver.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `tests.support.authority` | `TEST_AUTHORITY_HEADER`, `as_authority`, `http_authority_override`, `mint_agent_key` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/tests/support/authority.py"]
    n4["backend/tests/test_delivery_scenarios.py"]
    n5["backend/tests/test_support_authority.py"]
    n1 --> n0
    n3 --> n2
    n4 --> n1
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/support_authority.md"
    click n4 "../modules/test_delivery_scenarios.md"
    click n5 "../modules/test_support_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [support_authority](../modules/support_authority.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_client` | `()` | — | — |
| `managed_workspace` | `(monkeypatch)` | `@pytest.fixture` | — |
| `test_one_client_switches_authority_per_call_and_the_real_checks_decide` | *(async)* `(delivery_store)` | `@pytest.mark.usefixtures('http_authority_override', 'managed_workspace')` | — |
| `test_requests_without_the_header_go_through_the_real_resolver` | *(async)* `(delivery_store)` | `@pytest.mark.usefixtures('http_authority_override', 'managed_workspace')` | — |
| `test_the_helper_refuses_to_run_without_its_fixture` | *(async)* `()` | — | — |
| `test_an_agent_key_reaches_a_route_that_authenticates_it_in_a_dependency` | *(async)* `(delivery_store)` | `@pytest.mark.usefixtures('http_authority_override', 'managed_workspace')` | — |
| `test_an_agent_key_is_only_for_an_agent_and_minting_needs_an_actor` | *(async)* `(delivery_store)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
