# _MutationResult

**Location:** `backend/app/services/agent_model_catalog_service.py:78`
**Kind:** Class
**Bases:** —
**Module:** [agent_model_catalog_service](../modules/agent_model_catalog_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_MutationResult` in `backend/app/services/agent_model_catalog_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `target_type` | `Literal['model_catalog', 'model_binding', 'routing_qualification_key', 'routing_calibration_contract', 'model_card']` | *required* | — |
| `target_id` | `int` | *required* | — |
| `authoritative_revision` | `int` | *required* | — |
| `result` | `dict[str, Any]` | *required* | — |
| `invalidated_assignment_ids` | `tuple[int, ...]` | `()` | — |
| `audit_event_ids` | `tuple[int, ...]` | `()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_MutationResult (backend/app/services/agent_model_catalog_service.py)"]
    n1["ModelCardService._result (backend/app/services/model_card_service.py)"]
    n2["RoutingCalibrationContractService._result (backend/app/services/routing_calibration_contract_service.py)"]
    n3["RoutingQualificationKeyService._result (backend/app/services/routing_qualification_key_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agent_model_catalog_service.md"
    click n1 "../modules/model_card_service.md"
    click n2 "../modules/routing_calibration_contract_service.md"
    click n3 "../modules/routing_qualification_key_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | 0 | `audit_event_ids`, `authoritative_revision`, `invalidated_assignment_ids`, `result`, `target_id`, `target_type` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCardService._result` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `ModelCardService._result` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `RoutingCalibrationContractService._result` | call | [routing_calibration_contract_service](../modules/routing_calibration_contract_service.md) | 1 |
| `RoutingCalibrationContractService._result` | type_reference | [routing_calibration_contract_service](../modules/routing_calibration_contract_service.md) | — |
| `RoutingQualificationKeyService._result` | call | [routing_qualification_key_service](../modules/routing_qualification_key_service.md) | 1 |
| `RoutingQualificationKeyService._result` | type_reference | [routing_qualification_key_service](../modules/routing_qualification_key_service.md) | — |
