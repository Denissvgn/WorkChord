# json_array_has_text

**Location:** `backend/app/sql_semantics.py:69`
**Kind:** Class
**Bases:** `FunctionElement`
**Module:** [sql_semantics](../modules/sql_semantics.md)

## Description

True when a JSON array column holds at least one element that is not blank.

Blank means empty after trimming spaces, tabs and line breaks. A value that is not an array
counts as holding nothing.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["json_array_has_text (backend/app/sql_semantics.py)"]
    n1["FunctionElement"]
    n2["TriageService._needs_details_condition (backend/app/services/triage_service.py)"]
    n3["_postgresql_json_array_has_text (backend/app/sql_semantics.py)"]
    n4["_sqlite_json_array_has_text (backend/app/sql_semantics.py)"]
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
| `TriageService._needs_details_condition` | call | [triage_service](../modules/triage_service.md) | 1 |
| `_postgresql_json_array_has_text` | type_reference | [sql_semantics](../modules/sql_semantics.md) | — |
| `_sqlite_json_array_has_text` | type_reference | [sql_semantics](../modules/sql_semantics.md) | — |
