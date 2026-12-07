# test_mcp_quota_card_tools Module

**Path:** `backend/tests/test_mcp_quota_card_tools.py`

## Description

MCP tools for supplier quota, model capacity and model cards: same content and authority as the HTTP reads.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.models.agent` | `AgentActor` |
| `app.models.supplier_quota` | `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.services.agent_service` | `hash_api_key` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_supplier_cost_limits` | `_allocate`, `_api_account` |
| `tests.test_supplier_quota` | `CATALOG_KEY`, `NOW`, `OPERATOR`, `PM`, `PM_KEY`, `_client`, `_measurement`, `_store`, `_worker`, `clock`, `operator_key` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_server.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/supplier_quota.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/tests/test_delivery_scenarios.py"]
    n5["backend/tests/test_mcp_quota_card_tools.py"]
    n6["backend/tests/test_supplier_cost_limits.py"]
    n7["backend/tests/test_supplier_quota.py"]
    n0 --> n1
    n0 --> n3
    n3 --> n1
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    click n0 "../modules/mcp_server.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/models_supplier_quota.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/test_delivery_scenarios.md"
    click n5 "../modules/test_mcp_quota_card_tools.md"
    click n6 "../modules/test_supplier_cost_limits.md"
    click n7 "../modules/test_supplier_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) |
| Outbound | [test_supplier_quota](../modules/test_supplier_quota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `mcp_store` | `(delivery_store)` | `@pytest.fixture` | — |
| `call` | *(async)* `(name, key, **arguments)` | — | — |
| `refusal` | *(async)* `(name, key, **arguments)` | — | — |
| `_author` | *(async)* `(factory)` | — | — |
| `_detail` | `(message)` | — | — |
| `_command` | `(tag)` | — | — |
| `_without_clock` | `(value)` | — | Drop the fields that read the wall clock between two reads. |
| `test_the_tools_are_listed_with_their_read_and_write_hints` | *(async)* `()` | — | — |
| `test_a_worker_reports_a_measurement_and_a_pm_reads_the_same_quota_and_capacity_as_http` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_a_bad_measurement_is_refused_with_the_http_code` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_quota_and_capacity_reads_name_the_missing_scope` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_cards_are_created_and_read_with_the_http_content_and_filters` | *(async)* `(mcp_store, operator_key)` | — | — |
| `test_creating_a_card_needs_the_catalog_scope_and_refuses_what_http_refuses` | *(async)* `(mcp_store, operator_key)` | — | — |
| `test_card_reads_refuse_the_input_http_refuses` | *(async)* `(mcp_store, operator_key)` | — | — |
| `_api_scenario` | *(async)* `(factory, scenario)` | — | An API account with two bound agents holding different allocations. |
| `test_a_worker_sees_only_its_own_allocation_and_agent_in_the_measurement_response` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_a_worker_reads_its_own_capacity_and_nobody_elses` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
