# AdvisoryAnswer

**Location:** `backend/app/cli/iteration_advisory.py:507`
**Kind:** Pydantic model
**Bases:** `_Written`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

The reviewer's file. It is read again as a whole, because only the reviewer's own process wrote it.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `kind` | `Literal['workchord-advisory-v1']` | `kind` | Yes | No | — | — | — | — |
| `part` | `Literal['answer']` | `part` | Yes | No | — | — | — | — |
| `packet_sha256` | `str` | `packet_sha256` | Yes | No | — | — | — | — |
| `answered_at` | `str` | `answered_at` | Yes | No | — | — | — | — |
| `reviewer` | `AdvisoryReviewer` | `reviewer` | Yes | No | — | — | — | — |
| `assessment` | `AdvisoryAssessment` | `assessment` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdvisoryAnswer (backend/app/cli/iteration_advisory.py)"]
    n1["_Written (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 0 | `answered_at`, `assessment`, `kind`, `packet_sha256`, `part`, `reviewer` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_Written` | [iteration_advisory](../modules/iteration_advisory.md) |
