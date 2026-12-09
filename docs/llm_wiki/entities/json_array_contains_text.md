# json_array_contains_text

**Location:** `backend/app/sql_semantics.py:102`
**Kind:** Class
**Bases:** `FunctionElement`
**Module:** [sql_semantics](../modules/sql_semantics.md)

## Description

True when a JSON array column holds an element equal to the given text, compared exactly.

A value that is not an array holds nothing. Usage: ``json_array_contains_text(column, "defect")``.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["json_array_contains_text (backend/app/sql_semantics.py)"]
    n1["FunctionElement"]
    n2["TriageService._filtered_list_query (backend/app/services/triage_service.py)"]
    n3["_postgresql_json_array_contains_text (backend/app/sql_semantics.py)"]
    n4["_sqlite_json_array_contains_text (backend/app/sql_semantics.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/sql_semantics.md"
    click n2 "../modules/triage_service.md"
    click n3 "../modules/sql_semantics.md"
    click n4 "../modules/sql_semantics.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sql_semantics](../modules/sql_semantics.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `FunctionElement` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TriageService._filtered_list_query` | call | [triage_service](../modules/triage_service.md) | 1 |
| `_postgresql_json_array_contains_text` | type_reference | [sql_semantics](../modules/sql_semantics.md) | — |
| `_sqlite_json_array_contains_text` | type_reference | [sql_semantics](../modules/sql_semantics.md) | — |
