# TaskBrief

**Location:** `backend/app/schemas/task_brief.py:27`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_brief](../modules/schemas_task_brief.md)

## Description

_Auto-generated from `TaskBrief` in `backend/app/schemas/task_brief.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `unique_criteria` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `schema_version` | `Literal[1]` | `schema_version` | No | No | `1` | — | — | — |
| `goal` | `str` | `goal` | No | No | `''` | max_length=8000 | — | — |
| `context` | `str` | `context` | No | No | `''` | max_length=20000 | — | — |
| `scope` | `str` | `scope` | No | No | `''` | max_length=12000 | — | — |
| `exclusions` | `str` | `exclusions` | No | No | `''` | max_length=12000 | — | — |
| `acceptance_criteria` | `list[BriefCriterion]` | `acceptance_criteria` | No | No | factory: `list` | max_length=100 | — | — |
| `verification` | `str` | `verification` | No | No | `''` | max_length=12000 | — | — |
| `artifact_expectations` | `str` | `artifact_expectations` | No | No | `''` | max_length=12000 | — | — |
| `routing` | `TaskRouting \| None` | `routing` | No | Yes | `None` | — | — | First rung, escalation and reviewer as catalog entries; the brief text renders a Routing section from it. |
| `owner_approval_gate` | `bool` | `owner_approval_gate` | No | No | `False` | — | — | Work that depends on this task starts only after the owner's approval of it is recorded (POST /api/tasks/{task_id}/approvals). A writer that leaves it out keeps it. Like routing, it does not change what is accepted, so it leaves the brief revision and criterion evidence as they are. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `unique_criteria` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskBrief (backend/app/schemas/task_brief.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/llm.py"]
    n3["backend/app/schemas/task.py"]
    n4["backend/app/schemas/template.py"]
    n5["TriageItemResponse.brief (backend/app/schemas/triage.py)"]
    n6["brief_from_draft (backend/app/services/task_brief_service.py)"]
    n7["brief_payload (backend/app/services/task_brief_service.py)"]
    n8["import_legacy_brief (backend/app/services/task_brief_service.py)"]
    n9["render_brief (backend/app/services/task_brief_service.py)"]
    n10["TaskBriefService.apply_brief (backend/app/services/task_brief_service.py)"]
    n11["backend/app/services/task_routing_service.py"]
    n12["test_manual_handoff_and_reopened_work (backend/tests/test_acceptance_attribution.py)"]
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
    click n0 "../modules/schemas_task_brief.md"
    click n2 "../modules/schemas_llm.md"
    click n3 "../modules/schemas_task.md"
    click n4 "../modules/schemas_template.md"
    click n5 "../modules/schemas_triage.md"
    click n6 "../modules/task_brief_service.md"
    click n7 "../modules/task_brief_service.md"
    click n8 "../modules/task_brief_service.md"
    click n9 "../modules/task_brief_service.md"
    click n10 "../modules/task_brief_service.md"
    click n11 "../modules/task_routing_service.md"
    click n12 "../modules/test_acceptance_attribution.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_brief](../modules/schemas_task_brief.md) | 1 | `acceptance_criteria`, `artifact_expectations`, `context`, `exclusions`, `goal`, `owner_approval_gate`, `routing`, `schema_version`, `scope`, `verification` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `llm` | import | [schemas_llm](../modules/schemas_llm.md) | — |
| `task` | import | [schemas_task](../modules/schemas_task.md) | — |
| `template` | import | [schemas_template](../modules/schemas_template.md) | — |
| `TriageItemResponse.brief` | type_reference | [schemas_triage](../modules/schemas_triage.md) | — |
| `brief_from_draft` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `brief_from_draft` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |
| `brief_payload` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |
| `import_legacy_brief` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |
| `render_brief` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |
| `TaskBriefService.apply_brief` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |
| `task_routing_service` | import | [task_routing_service](../modules/task_routing_service.md) | — |
| `test_manual_handoff_and_reopened_work` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 1 |

> References: showing 12 of 35 logical references; 23 omitted by the 12-row generated summary limit.
