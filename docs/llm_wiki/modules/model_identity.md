# model_identity Module

**Path:** `backend/app/services/model_identity.py`

## Description

Runtime reports are compared with the configured alias, never a storage key.

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/agent_work_service.py"]
    n1["backend/app/services/execution_reconciliation.py"]
    n2["backend/app/services/model_identity.py"]
    n3["backend/app/services/retained_planning_output.py"]
    n4["backend/app/services/review_provenance.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n2
    n4 --> n3
    click n0 "../modules/agent_work_service.md"
    click n1 "../modules/execution_reconciliation.md"
    click n2 "../modules/model_identity.md"
    click n3 "../modules/retained_planning_output.md"
    click n4 "../modules/review_provenance.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [execution_reconciliation](../modules/execution_reconciliation.md) |
| Inbound | [retained_planning_output](../modules/retained_planning_output.md) |
| Inbound | [review_provenance](../modules/review_provenance.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `matches_runtime_model` | `(reported: str \| None, configured: str \| None) -> bool` | — | Keep versions, provider syntax and effort suffixes significant. |
