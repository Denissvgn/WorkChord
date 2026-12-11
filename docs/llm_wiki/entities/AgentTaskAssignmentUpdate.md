# AgentTaskAssignmentUpdate

**Location:** `backend/app/schemas/agent.py:782`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

PM command to reorder, reassign, or cancel a queued assignment.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `Optional[int]` | `actor_id` | No | Yes | `None` | — | — | — |
| `review_binding_id` | `int \| None` | `review_binding_id` | No | Yes | `None` | ge=1 | — | — |
| `review_evidence_id` | `int \| None` | `review_evidence_id` | No | Yes | `None` | ge=1; strict=True | — | — |
| `queue_rank` | `Optional[int]` | `queue_rank` | No | Yes | `None` | ge=0 | — | — |
| `not_before` | `Optional[datetime]` | `not_before` | No | Yes | `None` | — | — | — |
| `reviewer_profile_id` | `Optional[int]` | `reviewer_profile_id` | No | Yes | `None` | — | — | — |
| `state` | `Optional[Literal['queued', 'cancelled']]` | `state` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | max_length=unknown (MAX_AGENT_TEXT_LENGTH) | — | — |
| `expected_queue_revision` | `int` | `expected_queue_revision` | Yes | No | — | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTaskAssignmentUpdate (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["update_agent_assignment (backend/app/routers/agent.py)"]
    n4["AgentWorkService._assignment_update_only_removes_or_orders (backend/app/services/agent_work_service.py)"]
    n5["AgentWorkService.update_assignment (backend/app/services/agent_work_service.py)"]
    n6["backend/tests/support/runtime_peer.py"]
    n7["backend/tests/test_agent_model_catalog_api.py"]
    n8["test_wave6_scenario_11_reassignment_without_fresh_preview_is_rejected (backend/tests/test_agent_routing_wave6_qualification.py)"]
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
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/runtime_peer.md"
    click n7 "../modules/test_agent_model_catalog_api.md"
    click n8 "../modules/test_agent_routing_wave6_qualification.md"
    click n9 "../modules/test_scoped_review_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `actor_id`, `expected_queue_revision`, `not_before`, `queue_rank`, `reason`, `review_binding_id`, `review_evidence_id`, `reviewer_profile_id`, `state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `update_agent_assignment` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._assignment_update_only_removes_or_orders` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.update_assignment` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `runtime_peer` | import | [runtime_peer](../modules/runtime_peer.md) | — |
| `test_agent_model_catalog_api` | import | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | — |
| `test_wave6_scenario_11_reassignment_without_fresh_preview_is_rejected` | call | [test_agent_routing_wave6_qualification](../modules/test_agent_routing_wave6_qualification.md) | 1 |
| `test_scoped_source_packet_from_submission_through_verdict` | call | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) | 2 |
