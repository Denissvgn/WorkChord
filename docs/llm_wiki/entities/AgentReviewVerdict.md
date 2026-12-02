# AgentReviewVerdict

**Location:** `backend/app/schemas/agent.py:1249`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Verifier-scoped pass or rejection command.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_verification_packet` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `observed_model` | `str \| None` | `observed_model` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `reviewed_candidate_digest` | `str \| None` | `reviewed_candidate_digest` | No | Yes | `None` | pattern='^[a-f0-9]{64}$' | — | — |
| `reviewed_packet_sha256` | `str \| None` | `reviewed_packet_sha256` | No | Yes | `None` | pattern='^[a-f0-9]{64}$' | — | — |
| `assignment_id` | `int` | `assignment_id` | Yes | No | — | — | — | — |
| `verdict` | `Literal['pass', 'reject']` | `verdict` | Yes | No | — | — | — | — |
| `expected_task_version` | `int` | `expected_task_version` | Yes | No | — | ge=1 | — | — |
| `evidence` | `dict[str, Any]` | `evidence` | Yes | No | — | max_length=100; min_length=1 | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | max_length=4000 | — | — |
| `rework_actor_id` | `Optional[int]` | `rework_actor_id` | No | Yes | `None` | — | — | — |
| `rework_queue_rank` | `int` | `rework_queue_rank` | No | No | `0` | ge=0 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_verification_packet` | `()` | `@model_validator(mode='after')` | Require bounded evidence and a reason for every rejection. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentReviewVerdict (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["backend/app/cli/iteration_review.py"]
    n3["submit_review_verdict (backend/app/mcp_agent_tools.py)"]
    n4["submit_my_agent_review_verdict (backend/app/routers/agent.py)"]
    n5["AgentWorkService._record_merge_approval (backend/app/services/agent_work_service.py)"]
    n6["AgentWorkService.review (backend/app/services/agent_work_service.py)"]
    n7["backend/tests/support/runtime_peer.py"]
    n8["test_inactive_rollout_blocks_queued_model_aware_verification_review (backend/tests/test_agent_routing_rollout.py)"]
    n9["test_rejection_telemetry_normalizes_adversarial_legacy_lineage (backend/tests/test_agent_routing_service.py)"]
    n10["test_omitted_review_fields_preserve_preexisting_idempotency_hashes (backend/tests/test_review_provenance.py)"]
    n11["test_supervised_execution_and_exact_independent_review (backend/tests/test_review_provenance.py)"]
    n12["test_scoped_source_packet_from_submission_through_verdict (backend/tests/test_scoped_review_evidence.py)"]
    n13["test_managed_assigned_submission_and_independent_rework (backend/tests/test_task_domain.py)"]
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
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/iteration_review.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/runtime_peer.md"
    click n8 "../modules/test_agent_routing_rollout.md"
    click n9 "../modules/test_agent_routing_service.md"
    click n10 "../modules/test_review_provenance.md"
    click n11 "../modules/test_review_provenance.md"
    click n12 "../modules/test_scoped_review_evidence.md"
    click n13 "../modules/test_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `assignment_id`, `evidence`, `expected_task_version`, `observed_model`, `reason`, `reviewed_candidate_digest`, `reviewed_packet_sha256`, `rework_actor_id`, `rework_queue_rank`, `verdict` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_review` | import | [iteration_review](../modules/iteration_review.md) | — |
| `submit_review_verdict` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `submit_my_agent_review_verdict` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._record_merge_approval` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.review` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `runtime_peer` | import | [runtime_peer](../modules/runtime_peer.md) | — |
| `test_inactive_rollout_blocks_queued_model_aware_verification_review` | call | [test_agent_routing_rollout](../modules/test_agent_routing_rollout.md) | 1 |
| `test_rejection_telemetry_normalizes_adversarial_legacy_lineage` | call | [test_agent_routing_service](../modules/test_agent_routing_service.md) | 1 |
| `test_omitted_review_fields_preserve_preexisting_idempotency_hashes` | call | [test_review_provenance](../modules/test_review_provenance.md) | 1 |
| `test_supervised_execution_and_exact_independent_review` | call | [test_review_provenance](../modules/test_review_provenance.md) | 1 |
| `test_scoped_source_packet_from_submission_through_verdict` | call | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) | 1 |
| `test_managed_assigned_submission_and_independent_rework` | call | [test_task_domain](../modules/test_task_domain.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
