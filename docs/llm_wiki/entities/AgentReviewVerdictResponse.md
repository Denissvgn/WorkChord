# AgentReviewVerdictResponse

**Location:** `backend/app/schemas/agent.py:1366`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Verification result plus optional rework assignment.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `review_assignment` | `AgentTaskAssignmentResponse` | `review_assignment` | Yes | No | — | — | — | — |
| `task` | `TaskResponse` | `task` | Yes | No | — | — | — | — |
| `rework_assignment` | `Optional[AgentTaskAssignmentResponse]` | `rework_assignment` | No | Yes | `None` | — | — | — |
| `rework_handoff` | `AgentReworkHandoff \| None` | `rework_handoff` | No | Yes | `None` | — | — | — |
| `merge_approval` | `AgentMergeApprovalReceipt \| None` | `merge_approval` | No | Yes | `None` | — | — | Present when a pass was recorded as a non-closing approval because the delivery pull request is not verified as merged. The task stays Implemented; close it from this receipt after the merge. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentReviewVerdictResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["submit_my_agent_review_verdict (backend/app/routers/agent.py)"]
    n3["AgentWorkService._record_merge_approval (backend/app/services/agent_work_service.py)"]
    n4["AgentWorkService.review (backend/app/services/agent_work_service.py)"]
    n5["backend/app/services/review_provenance.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/review_provenance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `merge_approval`, `review_assignment`, `rework_assignment`, `rework_handoff`, `task` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `submit_my_agent_review_verdict` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._record_merge_approval` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService._record_merge_approval` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.review` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.review` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `review_provenance` | import | [review_provenance](../modules/review_provenance.md) | — |
