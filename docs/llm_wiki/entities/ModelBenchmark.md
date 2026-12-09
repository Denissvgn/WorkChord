# ModelBenchmark

**Location:** `backend/app/schemas/model_card.py:113`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelBenchmark` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]` | `name` | Yes | No | — | StringConstraints(strip_whitespace=True, min_length=1, max_length=120) | — | — |
| `score` | `float` | `score` | Yes | No | — | — | — | — |
| `unit` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]` | `unit` | Yes | No | — | StringConstraints(strip_whitespace=True, min_length=1, max_length=40) | — | — |
| `rank` | `int \| None` | `rank` | No | Yes | `None` | ge=1 | — | — |
| `source_kind` | `BenchmarkSource` | `source_kind` | Yes | No | — | — | — | — |
| `as_of` | `date \| None` | `as_of` | No | Yes | `None` | — | — | When the score was measured; null when the source states no date. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelBenchmark (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["_CardFields.validate_benchmarks (backend/app/schemas/model_card.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `as_of`, `name`, `rank`, `score`, `source_kind`, `unit` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_CardFields.validate_benchmarks` | type_reference | [schemas_model_card](../modules/schemas_model_card.md) | — |
