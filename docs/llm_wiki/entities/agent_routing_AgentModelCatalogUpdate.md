# AgentModelCatalogUpdate

**Location:** `backend/app/schemas/agent_routing.py:316`
**Kind:** Pydantic model
**Bases:** `RoutingContractModel`
**Module:** [agent_routing](../modules/agent_routing.md)

## Description

Optimistic partial update for one catalog entry.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_qualification_keys` | field | qualification_keys | before | — |
| `require_integer_reasoning_tier` | field | reasoning_tier | before | — |
| `strip_optional_text` | field | provider, configured_model_alias | after | — |
| `validate_modality_tags` | field | modality_tags | after | — |
| `require_catalog_change` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `PositiveRevision` | `expected_revision` | Yes | No | — | — | — | — |
| `provider` | `str \| None` | `provider` | No | Yes | `None` | max_length=120; min_length=1 | — | — |
| `publisher_key` | `RoutingKey \| None` | `publisher_key` | No | Yes | `None` | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `reasoning_tier` | `ReasoningTier \| None` | `reasoning_tier` | No | Yes | `None` | — | — | — |
| `effort` | `ModelEffortSetting \| None` | `effort` | No | Yes | `None` | — | — | — |
| `context_tier` | `ModelContextTier \| None` | `context_tier` | No | Yes | `None` | — | — | — |
| `modality_tags` | `list[str] \| None` | `modality_tags` | No | Yes | `None` | — | — | — |
| `cost_tier` | `ModelCostTier \| None` | `cost_tier` | No | Yes | `None` | — | — | — |
| `local_first` | `bool \| None` | `local_first` | No | Yes | `None` | — | — | — |
| `latency_tier` | `ModelLatencyTier \| None` | `latency_tier` | No | Yes | `None` | — | — | — |
| `qualification_keys` | `list[str] \| None` | `qualification_keys` | No | Yes | `None` | — | — | Replaces the entry's qualification keys. An effort change without this field clears them. |
| `enabled` | `Literal[True] \| None` | `enabled` | No | Yes | `None` | — | — | — |
| `last_verified_at` | `datetime \| None` | `last_verified_at` | No | Yes | `None` | — | — | — |
| `reconcile_live_assignments` | `bool` | `reconcile_live_assignments` | No | No | `False` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_qualification_keys` | `(value: Any) -> Any` | `@field_validator('qualification_keys', mode='before')`, `@classmethod` | — |
| `require_integer_reasoning_tier` | `(value: Any) -> Any` | `@field_validator('reasoning_tier', mode='before')`, `@classmethod` | — |
| `strip_optional_text` | `(value: str \| None) -> str \| None` | `@field_validator('provider', 'configured_model_alias')`, `@classmethod` | — |
| `validate_modality_tags` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('modality_tags')`, `@classmethod` | — |
| `require_catalog_change` | `() -> 'AgentModelCatalogUpdate'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentModelCatalogUpdate (backend/app/schemas/agent_routing.py)"]
    n1["RoutingContractModel (backend/app/schemas/agent_routing.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["update_agent_model_catalog_entry (backend/app/routers/agent_catalog.py)"]
    n4["AgentModelCatalogUpdate.require_catalog_change (backend/app/schemas/agent_routing.py)"]
    n5["AgentModelCatalogService.update_catalog (backend/app/services/agent_model_catalog_service.py)"]
    n6["test_model_updates_reject_null_for_non_nullable_fields (backend/tests/test_agent_model_catalog_api.py)"]
    n7["test_catalog_effort_defaults_to_unknown_and_refuses_values_outside_the_vocabulary (backend/tests/test_agent_routing_wave3_contract.py)"]
    n8["test_a_rejected_command_leaves_nothing_and_its_key_stays_free (backend/tests/test_model_command_audit.py)"]
    n9["test_commands_on_one_session_never_share_a_reason_or_correlation (backend/tests/test_model_command_audit.py)"]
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
    click n7 "../modules/test_agent_routing_wave3_contract.md"
    click n8 "../modules/test_model_command_audit.md"
    click n9 "../modules/test_model_command_audit.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing](../modules/agent_routing.md) | 5 | `configured_model_alias`, `context_tier`, `cost_tier`, `effort`, `enabled`, `expected_revision`, `last_verified_at`, `latency_tier`, `local_first`, `modality_tags`, `provider`, `publisher_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RoutingContractModel` | [agent_routing](../modules/agent_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `update_agent_model_catalog_entry` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `AgentModelCatalogUpdate.require_catalog_change` | type_reference | [agent_routing](../modules/agent_routing.md) | — |
| `AgentModelCatalogService.update_catalog` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `test_model_updates_reject_null_for_non_nullable_fields` | type_reference | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | — |
| `test_catalog_effort_defaults_to_unknown_and_refuses_values_outside_the_vocabulary` | call | [test_agent_routing_wave3_contract](../modules/test_agent_routing_wave3_contract.md) | 3 |
| `test_a_rejected_command_leaves_nothing_and_its_key_stays_free` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
