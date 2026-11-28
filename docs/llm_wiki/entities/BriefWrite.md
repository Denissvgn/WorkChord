# BriefWrite

**Location:** `backend/app/schemas/task_brief.py:48`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_brief](../modules/schemas_task_brief.md)

## Description

_Auto-generated from `BriefWrite` in `backend/app/schemas/task_brief.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_version` | `int` | `expected_version` | Yes | No | — | ge=1 | — | — |
| `brief` | `TaskBrief` | `brief` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BriefWrite (backend/app/schemas/task_brief.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["write_task_brief (backend/app/routers/task_domain.py)"]
    n4["test_changed_criterion_invalidates_restarted_worker_evidence (backend/tests/test_agent_runtime_recovery.py)"]
    n5["test_submitted_evidence_matches_rest_mcp_and_ui_fixture (backend/tests/test_criterion_evidence_contract.py)"]
    n6["test_a_brief_change_still_makes_acceptance_stale (backend/tests/test_delivery_merge_prerequisites.py)"]
    n7["test_criteria_keep_identity_and_explicit_revisions (backend/tests/test_task_domain.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_task_brief.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/test_agent_runtime_recovery.md"
    click n5 "../modules/test_criterion_evidence_contract.md"
    click n6 "../modules/test_delivery_merge_prerequisites.md"
    click n7 "../modules/test_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_brief](../modules/schemas_task_brief.md) | 0 | `brief`, `expected_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `write_task_brief` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `test_changed_criterion_invalidates_restarted_worker_evidence` | call | [test_agent_runtime_recovery](../modules/test_agent_runtime_recovery.md) | 1 |
| `test_submitted_evidence_matches_rest_mcp_and_ui_fixture` | call | [test_criterion_evidence_contract](../modules/test_criterion_evidence_contract.md) | 1 |
| `test_a_brief_change_still_makes_acceptance_stale` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |
| `test_criteria_keep_identity_and_explicit_revisions` | call | [test_task_domain](../modules/test_task_domain.md) | 3 |
