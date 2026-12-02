# BriefCriterion

**Location:** `backend/app/schemas/task_brief.py:12`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_brief](../modules/schemas_task_brief.md)

## Description

_Auto-generated from `BriefCriterion` in `backend/app/schemas/task_brief.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `meaningful_text` | field | text | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `str` | `id` | No | No | factory: `lambda: uuid4().hex` | max_length=64; min_length=1; pattern='^[a-zA-Z0-9_-]+$' | — | — |
| `revision` | `int` | `revision` | No | No | `1` | ge=1 | — | — |
| `text` | `str` | `text` | Yes | No | — | max_length=4000; min_length=1 | — | — |
| `verification` | `str` | `verification` | No | No | `''` | max_length=4000 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `meaningful_text` | `(value)` | `@field_validator('text')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BriefCriterion (backend/app/schemas/task_brief.py)"]
    n1["BaseModel"]
    n2["brief_from_draft (backend/app/services/task_brief_service.py)"]
    n3["test_manual_handoff_and_reopened_work (backend/tests/test_acceptance_attribution.py)"]
    n4["seed_work (backend/tests/test_agent_runtime_recovery.py)"]
    n5["test_worker_context_identifies_authoritative_brief (backend/tests/test_agent_work_routing_lineage.py)"]
    n6["accepted_work (backend/tests/test_delivery_metrics.py)"]
    n7["test_review_override_header_waives_only_self_review_on_an_owner_override (backend/tests/test_owner_override_acceptance.py)"]
    n8["test_compatibility_review_uses_receipted_worker_and_evidence (backend/tests/test_review_provenance_transports.py)"]
    n9["test_open_pr_rework_follows_effective_policy (backend/tests/test_review_provenance_transports.py)"]
    n10["_brief (backend/tests/test_schedule_follows_actual_dates.py)"]
    n11["test_two_provider_merges_follow_independent_agent_acceptance (backend/tests/test_strict_delivery_evidence.py)"]
    n12["test_authenticated_shadow_handback (backend/tests/test_supervised_shadow_rework.py)"]
    n13["test_backlog_manual_execution_independent_review_and_reopen (backend/tests/test_task_domain.py)"]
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
    click n0 "../modules/schemas_task_brief.md"
    click n2 "../modules/task_brief_service.md"
    click n3 "../modules/test_acceptance_attribution.md"
    click n4 "../modules/test_agent_runtime_recovery.md"
    click n5 "../modules/test_agent_work_routing_lineage.md"
    click n6 "../modules/test_delivery_metrics.md"
    click n7 "../modules/test_owner_override_acceptance.md"
    click n8 "../modules/test_review_provenance_transports.md"
    click n9 "../modules/test_review_provenance_transports.md"
    click n10 "../modules/test_schedule_follows_actual_dates.md"
    click n11 "../modules/test_strict_delivery_evidence.md"
    click n12 "../modules/test_supervised_shadow_rework.md"
    click n13 "../modules/test_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_brief](../modules/schemas_task_brief.md) | 1 | `id`, `revision`, `text`, `verification` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `brief_from_draft` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `test_manual_handoff_and_reopened_work` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 1 |
| `seed_work` | call | [test_agent_runtime_recovery](../modules/test_agent_runtime_recovery.md) | 1 |
| `test_worker_context_identifies_authoritative_brief` | call | [test_agent_work_routing_lineage](../modules/test_agent_work_routing_lineage.md) | 1 |
| `accepted_work` | call | [test_delivery_metrics](../modules/test_delivery_metrics.md) | 1 |
| `test_review_override_header_waives_only_self_review_on_an_owner_override` | call | [test_owner_override_acceptance](../modules/test_owner_override_acceptance.md) | 1 |
| `test_compatibility_review_uses_receipted_worker_and_evidence` | call | [test_review_provenance_transports](../modules/test_review_provenance_transports.md) | 1 |
| `test_open_pr_rework_follows_effective_policy` | call | [test_review_provenance_transports](../modules/test_review_provenance_transports.md) | 1 |
| `_brief` | call | [test_schedule_follows_actual_dates](../modules/test_schedule_follows_actual_dates.md) | 1 |
| `test_two_provider_merges_follow_independent_agent_acceptance` | call | [test_strict_delivery_evidence](../modules/test_strict_delivery_evidence.md) | 1 |
| `test_authenticated_shadow_handback` | call | [test_supervised_shadow_rework](../modules/test_supervised_shadow_rework.md) | 1 |
| `test_backlog_manual_execution_independent_review_and_reopen` | call | [test_task_domain](../modules/test_task_domain.md) | 1 |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.
