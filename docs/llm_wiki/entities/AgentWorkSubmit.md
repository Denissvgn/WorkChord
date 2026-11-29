# AgentWorkSubmit

**Location:** `backend/app/schemas/agent.py:1126`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Atomically submit an active assignment for verification.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_base_commit` | field | base_commit_url | after | — |
| `validate_branch_url` | field | branch_url | after | — |
| `validate_commit_urls` | field | commit_urls | after | — |
| `validate_artifact_links` | field | artifact_links | after | — |
| `validate_urls` | field | commit_url, pr_url | after | — |
| `validate_evidence_size` | field | evidence | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `criterion_progress` | `list[CriterionProgress]` | `criterion_progress` | No | No | factory: `list` | max_length=100 | — | — |
| `observed_model` | `str \| None` | `observed_model` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `base_commit_url` | `str \| None` | `base_commit_url` | No | Yes | `None` | max_length=1000 | — | — |
| `assignment_id` | `int` | `assignment_id` | Yes | No | — | — | — | — |
| `run_id` | `int` | `run_id` | Yes | No | — | — | — | — |
| `claim_id` | `str` | `claim_id` | Yes | No | — | max_length=64; min_length=16 | — | — |
| `claim_generation` | `int` | `claim_generation` | Yes | No | — | ge=1 | — | — |
| `expected_task_version` | `int` | `expected_task_version` | Yes | No | — | ge=1 | — | — |
| `summary` | `str` | `summary` | Yes | No | — | min_length=1; max_length=unknown (MAX_AGENT_TEXT_LENGTH) | — | — |
| `evidence` | `dict[str, Any]` | `evidence` | Yes | No | — | min_length=1; max_length=unknown (MAX_AGENT_JSON_FIELDS) | — | — |
| `artifact_links` | `list[str]` | `artifact_links` | No | No | factory: `list` | max_length=unknown (MAX_AGENT_ARTIFACT_LINKS) | — | — |
| `commit_url` | `Optional[str]` | `commit_url` | No | Yes | `None` | max_length=1000 | — | — |
| `pr_url` | `Optional[str]` | `pr_url` | No | Yes | `None` | max_length=1000 | — | — |
| `branch_url` | `Optional[str]` | `branch_url` | No | Yes | `None` | max_length=1000 | — | GitHub branch URL of the work; WorkChord links it to the task. |
| `commit_urls` | `list[str]` | `commit_urls` | No | No | factory: `list` | max_length=unknown (MAX_AGENT_ARTIFACT_LINKS) | — | GitHub commit URLs of the work, full SHA; WorkChord links each to the task. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_base_commit` | `(value)` | `@field_validator('base_commit_url')`, `@classmethod` | — |
| `validate_branch_url` | `(value: Optional[str]) -> Optional[str]` | `@field_validator('branch_url')`, `@classmethod` | — |
| `validate_commit_urls` | `(value: list[str]) -> list[str]` | `@field_validator('commit_urls')`, `@classmethod` | — |
| `validate_artifact_links` | `(value: list[str]) -> list[str]` | `@field_validator('artifact_links')`, `@classmethod` | — |
| `validate_urls` | `(value: Optional[str]) -> Optional[str]` | `@field_validator('commit_url', 'pr_url')`, `@classmethod` | — |
| `validate_evidence_size` | `(value: dict[str, Any]) -> dict[str, Any]` | `@field_validator('evidence')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentWorkSubmit (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["submit_my_work (backend/app/mcp_agent_tools.py)"]
    n4["submit_my_agent_work (backend/app/routers/agent.py)"]
    n5["AgentWorkService._submitted_github_links (backend/app/services/agent_work_service.py)"]
    n6["AgentWorkService._terminal_work (backend/app/services/agent_work_service.py)"]
    n7["AgentWorkService.submit (backend/app/services/agent_work_service.py)"]
    n8["backend/tests/support/runtime_peer.py"]
    n9["test_rejection_telemetry_normalizes_adversarial_legacy_lineage (backend/tests/test_agent_routing_service.py)"]
    n10["backend/tests/test_agent_skill_routing_guidance.py"]
    n11["backend/tests/test_iteration_publish.py"]
    n12["test_supervised_execution_and_exact_independent_review (backend/tests/test_review_provenance.py)"]
    n13["test_scoped_source_packet_from_submission_through_verdict (backend/tests/test_scoped_review_evidence.py)"]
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
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/agent_work_service.md"
    click n8 "../modules/runtime_peer.md"
    click n9 "../modules/test_agent_routing_service.md"
    click n10 "../modules/test_agent_skill_routing_guidance.md"
    click n11 "../modules/test_iteration_publish.md"
    click n12 "../modules/test_review_provenance.md"
    click n13 "../modules/test_scoped_review_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 6 | `artifact_links`, `assignment_id`, `base_commit_url`, `branch_url`, `claim_generation`, `claim_id`, `commit_url`, `commit_urls`, `criterion_progress`, `evidence`, `expected_task_version`, `observed_model` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_publish` | import | [iteration_publish](../modules/iteration_publish.md) | — |
| `submit_my_work` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `submit_my_agent_work` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._submitted_github_links` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService._terminal_work` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.submit` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `runtime_peer` | import | [runtime_peer](../modules/runtime_peer.md) | — |
| `test_rejection_telemetry_normalizes_adversarial_legacy_lineage` | call | [test_agent_routing_service](../modules/test_agent_routing_service.md) | 1 |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
| `test_iteration_publish` | import | [test_iteration_publish](../modules/test_iteration_publish.md) | — |
| `test_supervised_execution_and_exact_independent_review` | call | [test_review_provenance](../modules/test_review_provenance.md) | 1 |
| `test_scoped_source_packet_from_submission_through_verdict` | call | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) | 1 |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
