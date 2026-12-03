# _JSONDocument

**Location:** `backend/app/sql_semantics.py:50`
**Kind:** Class
**Bases:** `Cast`
**Module:** [sql_semantics](../modules/sql_semantics.md)

## Description

PostgreSQL JSON operators require a cast for text-backed event payloads.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_JSONDocument (backend/app/sql_semantics.py)"]
    n1["Cast"]
    n2["_sqlite_json_document (backend/app/sql_semantics.py)"]
    n3["json_text_field (backend/app/sql_semantics.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/sql_semantics.md"
    click n2 "../modules/sql_semantics.md"
    click n3 "../modules/sql_semantics.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [sql_semantics](../modules/sql_semantics.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Cast` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_sqlite_json_document` | type_reference | [sql_semantics](../modules/sql_semantics.md) | — |
| `json_text_field` | call | [sql_semantics](../modules/sql_semantics.md) | 1 |
