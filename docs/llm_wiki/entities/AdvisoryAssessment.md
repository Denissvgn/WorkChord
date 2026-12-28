# AdvisoryAssessment

**Location:** `backend/app/cli/iteration_advisory.py:114`
**Kind:** Pydantic model
**Bases:** `_Written`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

_Auto-generated from `AdvisoryAssessment` in `backend/app/cli/iteration_advisory.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `observed_model` | `Text` | `observed_model` | Yes | No | — | — | — | — |
| `checked` | `Text` | `checked` | Yes | No | — | — | — | — |
| `findings` | `list[AdvisoryFinding]` | `findings` | Yes | No | — | — | — | — |
| `earlier_findings` | `list[EarlierFinding]` | `earlier_findings` | Yes | No | — | — | — | — |
| `missing_evidence` | `list[MissingEvidence]` | `missing_evidence` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdvisoryAssessment (backend/app/cli/iteration_advisory.py)"]
    n1["_Written (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 0 | `checked`, `earlier_findings`, `findings`, `missing_evidence`, `observed_model` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_Written` | [iteration_advisory](../modules/iteration_advisory.md) |
