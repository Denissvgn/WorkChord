# TeamCleanupConfirmation

**Location:** `backend/app/schemas/team.py:29`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `TeamCleanupConfirmation` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `revision` | `str` | `revision` | Yes | No | — | pattern='^[a-f0-9]{64}$' | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamCleanupConfirmation (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["AgentDeletionPreview (backend/app/schemas/team.py)"]
    n3["BindingCleanupPreview (backend/app/schemas/team.py)"]
    n4["ModelCleanupPreview (backend/app/schemas/team.py)"]
    n5["TeamCleanupPreview (backend/app/schemas/team.py)"]
    n6["apply_binding_cleanup (backend/app/routers/team.py)"]
    n7["apply_model_cleanup (backend/app/routers/team.py)"]
    n8["archive_disabled_agent (backend/app/routers/team.py)"]
    n9["clean_team_directory (backend/app/routers/team.py)"]
    n10["delete_disabled_agent (backend/app/routers/team.py)"]
    n11["agent_deletion (backend/app/services/agent_deletion.py)"]
    n12["binding_cleanup (backend/app/services/model_binding_cleanup.py)"]
    n13["model_cleanup (backend/app/services/model_catalog_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/schemas_team.md"
    click n3 "../modules/schemas_team.md"
    click n4 "../modules/schemas_team.md"
    click n5 "../modules/schemas_team.md"
    click n6 "../modules/routers_team.md"
    click n7 "../modules/routers_team.md"
    click n8 "../modules/routers_team.md"
    click n9 "../modules/routers_team.md"
    click n10 "../modules/routers_team.md"
    click n11 "../modules/agent_deletion.md"
    click n12 "../modules/model_binding_cleanup.md"
    click n13 "../modules/model_catalog_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `AgentDeletionPreview` | [schemas_team](../modules/schemas_team.md) |
| Subclass | `BindingCleanupPreview` | [schemas_team](../modules/schemas_team.md) |
| Subclass | `ModelCleanupPreview` | [schemas_team](../modules/schemas_team.md) |
| Subclass | `TeamCleanupPreview` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_binding_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `apply_model_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `archive_disabled_agent` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `clean_team_directory` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `delete_disabled_agent` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `agent_deletion` | type_reference | [agent_deletion](../modules/agent_deletion.md) | — |
| `binding_cleanup` | type_reference | [model_binding_cleanup](../modules/model_binding_cleanup.md) | — |
| `model_cleanup` | type_reference | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | — |
