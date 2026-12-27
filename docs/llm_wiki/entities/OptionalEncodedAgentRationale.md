# OptionalEncodedAgentRationale

**Location:** `backend/app/utils/agent_rationale.py:85`
**Kind:** Type alias
**Bases:** —
**Module:** [agent_rationale](../modules/agent_rationale.md)
**Target:** `Annotated[str \| None, Depends(optional_encoded_agent_rationale)]`

## Description

_Auto-generated from `OptionalEncodedAgentRationale` in `backend/app/utils/agent_rationale.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OptionalEncodedAgentRationale (backend/app/utils/agent_rationale.py)"]
    n1["reconcile_run_provenance (backend/app/routers/agent_catalog.py)"]
    n2["reconcile_task_planning_window (backend/app/routers/agent_catalog.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/agent_rationale.md"
    click n1 "../modules/agent_catalog.md"
    click n2 "../modules/agent_catalog.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_rationale](../modules/agent_rationale.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `reconcile_run_provenance` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `reconcile_task_planning_window` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
