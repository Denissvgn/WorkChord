# test_mcp_quota_card_tools Module

**Path:** `backend/tests/test_mcp_quota_card_tools.py`

## Description

MCP tools for supplier quota, model capacity and model cards: same content and authority as the HTTP reads.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.config` | `get_settings` |
| `app.maintenance` | `scope_requirement_is_mutating` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding` |
| `app.models.supplier_quota` | `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.schemas.agent_team_setup` | `ROLE_SCOPE_PRESET_BY_ROLE`, `ROLE_SCOPE_PRESETS` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.supplier_quota_service` | `QUOTA_REPORT_SCOPES` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pydantic` | `BaseModel`, `field_validator`, `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_supplier_cost_limits` | `_allocate`, `_api_account` |
| `tests.test_supplier_quota` | `CATALOG_KEY`, `NOW`, `OPERATOR`, `PM`, `PM_KEY`, `_client`, `_measurement`, `_store`, `_subscription_account`, `_worker`, `clock`, `operator_key` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/maintenance.py"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/supplier_quota.py"]
    n5["backend/app/schemas/agent_team_setup.py"]
    n6["backend/app/services/agent_service.py"]
    n7["backend/app/services/supplier_quota_service.py"]
    n8["backend/tests/test_delivery_scenarios.py"]
    n9["backend/tests/test_mcp_quota_card_tools.py"]
    n10["backend/tests/test_supplier_cost_limits.py"]
    n11["backend/tests/test_supplier_quota.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n6
    n2 --> n7
    n6 --> n0
    n6 --> n3
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n8 --> n6
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n9 --> n11
    n10 --> n0
    n10 --> n3
    n10 --> n4
    n10 --> n6
    n10 --> n7
    n10 --> n8
    n10 --> n11
    n11 --> n0
    n11 --> n3
    n11 --> n4
    n11 --> n6
    n11 --> n7
    n11 --> n8
    click n0 "../modules/config.md"
    click n1 "../modules/app_maintenance.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_supplier_quota.md"
    click n5 "../modules/agent_team_setup.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/supplier_quota_service.md"
    click n8 "../modules/test_delivery_scenarios.md"
    click n9 "../modules/test_mcp_quota_card_tools.md"
    click n10 "../modules/test_supplier_cost_limits.md"
    click n11 "../modules/test_supplier_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_maintenance](../modules/app_maintenance.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) |
| Outbound | [test_supplier_quota](../modules/test_supplier_quota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `mcp_store` | `(delivery_store)` | `@pytest.fixture` | — |
| `call` | *(async)* `(name, key, **arguments)` | — | — |
| `refusal` | *(async)* `(name, key, **arguments)` | — | — |
| `_author` | *(async)* `(factory)` | — | — |
| `_role_scopes` | *(async)* `(factory, scenario)` | — | Give the scenario's worker and verifier the scopes their role preset grants. |
| `_detail` | `(message)` | — | — |
| `_command` | `(tag)` | — | — |
| `_without_clock` | `(value)` | — | Drop the fields that read the wall clock between two reads. |
| `test_the_tools_are_listed_with_their_read_and_write_hints` | *(async)* `()` | — | — |
| `test_a_worker_reports_a_measurement_and_a_pm_reads_the_same_quota_and_capacity_as_http` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_a_bad_measurement_is_refused_with_the_http_code` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_every_role_preset_reports_its_usage_and_the_report_is_a_fenced_mutation` | *(async)* `(mcp_store, clock, operator_key, monkeypatch)` | — | — |
| `test_rest_and_mcp_make_the_same_usage_report_decision` | *(async)* `(mcp_store, clock, operator_key, scopes)` | `@pytest.mark.parametrize('scopes', [(), ('tasks:read',), ('planning:read', 'team:read'), ('verification:read',)] + [(scope,) for scope in QUOTA_REPORT_SCOPES], ids=lambda scopes: '+'.join(scopes) or 'none')` | — |
| `test_quota_and_capacity_reads_name_the_missing_scope` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_cards_are_created_and_read_with_the_http_content_and_filters` | *(async)* `(mcp_store, operator_key)` | — | — |
| `test_creating_a_card_needs_the_catalog_scope_and_refuses_what_http_refuses` | *(async)* `(mcp_store, operator_key)` | — | — |
| `test_validation_refusals_carry_the_same_type_loc_and_msg_over_mcp_and_http` | *(async)* `(mcp_store, operator_key)` | — | — |
| `test_a_validation_context_holding_an_exception_does_not_reach_the_refusal` | `()` | — | — |
| `test_card_reads_refuse_the_input_http_refuses` | *(async)* `(mcp_store, operator_key)` | — | — |
| `_api_scenario` | *(async)* `(factory, scenario)` | — | An API account with two bound agents holding different allocations. |
| `test_a_worker_sees_only_its_own_allocation_and_agent_in_the_measurement_response` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
| `test_a_worker_reads_its_own_capacity_and_nobody_elses` | *(async)* `(mcp_store, clock, operator_key)` | — | — |
