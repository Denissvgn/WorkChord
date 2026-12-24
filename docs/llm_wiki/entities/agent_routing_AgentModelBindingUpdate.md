# AgentModelBindingUpdate

**Location:** `backend/app/schemas/agent_routing.py:476`
**Kind:** Pydantic model
**Bases:** `RoutingContractModel`
**Module:** [agent_routing](../modules/agent_routing.md)

## Description

Optimistic partial update for one actor-model binding.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_tool_tags` | field | tool_tags | after | — |
| `validate_data_policy_tags` | field | data_policy_tags | after | — |
| `require_binding_change` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `PositiveRevision` | `expected_revision` | Yes | No | — | — | — | — |
| `is_default` | `bool \| None` | `is_default` | No | Yes | `None` | — | — | — |
| `enabled` | `Literal[True] \| None` | `enabled` | No | Yes | `None` | — | — | — |
| `tool_tags` | `list[str] \| None` | `tool_tags` | No | Yes | `None` | — | — | — |
| `data_policy_tags` | `list[str] \| None` | `data_policy_tags` | No | Yes | `None` | — | — | — |
| `reconcile_live_assignments` | `bool` | `reconcile_live_assignments` | No | No | `False` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_tool_tags` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('tool_tags')`, `@classmethod` | — |
| `validate_data_policy_tags` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('data_policy_tags')`, `@classmethod` | — |
| `require_binding_change` | `() -> 'AgentModelBindingUpdate'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentModelBindingUpdate (backend/app/schemas/agent_routing.py)"]
    n1["RoutingContractModel (backend/app/schemas/agent_routing.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["update_agent_model_binding (backend/app/routers/agent_catalog.py)"]
    n4["AgentModelBindingUpdate.require_binding_change (backend/app/schemas/agent_routing.py)"]
    n5["AgentModelCatalogService.update_binding (backend/app/services/agent_model_catalog_service.py)"]
    n6["test_model_updates_reject_null_for_non_nullable_fields (backend/tests/test_agent_model_catalog_api.py)"]
    n7["test_commands_on_one_session_never_share_a_reason_or_correlation (backend/tests/test_model_command_audit.py)"]
    n8["test_sequential_reviews_share_a_delivery_without_sharing_a_verdict (backend/tests/test_reviewer_feasibility.py)"]
    n9["test_scoped_source_packet_from_submission_through_verdict (backend/tests/test_scoped_review_evidence.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/agent_routing.md"
    click n1 "../modules/agent_routing.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/agent_routing.md"
    click n5 "../modules/agent_model_catalog_service.md"
    click n6 "../modules/test_agent_model_catalog_api.md"
    click n7 "../modules/test_model_command_audit.md"
    click n8 "../modules/test_reviewer_feasibility.md"
    click n9 "../modules/test_scoped_review_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing](../modules/agent_routing.md) | 3 | `data_policy_tags`, `enabled`, `expected_revision`, `is_default`, `reconcile_live_assignments`, `tool_tags` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RoutingContractModel` | [agent_routing](../modules/agent_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `update_agent_model_binding` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `AgentModelBindingUpdate.require_binding_change` | type_reference | [agent_routing](../modules/agent_routing.md) | — |
| `AgentModelCatalogService.update_binding` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `test_model_updates_reject_null_for_non_nullable_fields` | type_reference | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | — |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_sequential_reviews_share_a_delivery_without_sharing_a_verdict` | call | [test_reviewer_feasibility](../modules/test_reviewer_feasibility.md) | 1 |
| `test_scoped_source_packet_from_submission_through_verdict` | call | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) | 2 |
