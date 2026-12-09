# sql_semantics Module

**Path:** `backend/app/sql_semantics.py`

## Description

Cross-dialect SQL expressions for the supported SQLite/PostgreSQL window.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `sqlalchemy` | `JSON`, `Boolean`, `func` |
| `sqlalchemy.ext.compiler` | `compiles` |
| `sqlalchemy.sql.expression` | `Cast`, `FunctionElement` |
| `typing` | `Any` |
| `unicodedata` | `unicodedata` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/sql_semantics.py"]
    n0 --> n1
    click n1 "../modules/sql_semantics.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_JSONDocument](../entities/JSONDocument.md) | 50 | `Cast` | PostgreSQL JSON operators require a cast for text-backed event payloads. |
| [json_array_has_text](../entities/json_array_has_text.md) | 69 | `FunctionElement` | True when a JSON array column holds at least one element that is not blank. |
| [json_array_contains_text](../entities/json_array_contains_text.md) | 102 | `FunctionElement` | True when a JSON array column holds an element equal to the given text, compared exactly. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalize_text` | `(value: str) -> str` | — | Normalize user search input without database-collation assumptions. |
| `_escaped_like` | `(value: str) -> str` | — | — |
| `portable_contains` | `(column: Any, value: str) -> Any` | — | Return the frozen portable substring contract. |
| `portable_case_insensitive_equal` | `(column: Any, value: str) -> Any` | — | Match ASCII identifiers case-insensitively and Unicode identifiers exactly. |
| `_sqlite_json_document` | `(element, compiler, **kwargs)` | `@compiles(_JSONDocument, 'sqlite')` | — |
| `json_text_field` | `(column, *path, integer = False)` | — | Extract a scalar from an event with the database's native JSON operators. |
| `_sqlite_json_array_has_text` | `(element, compiler, **kwargs)` | `@compiles(json_array_has_text, 'sqlite')` | — |
| `_postgresql_json_array_has_text` | `(element, compiler, **kwargs)` | `@compiles(json_array_has_text, 'postgresql')` | — |
| `_array_and_text` | `(element, compiler, **kwargs)` | — | — |
| `_sqlite_json_array_contains_text` | `(element, compiler, **kwargs)` | `@compiles(json_array_contains_text, 'sqlite')` | — |
| `_postgresql_json_array_contains_text` | `(element, compiler, **kwargs)` | `@compiles(json_array_contains_text, 'postgresql')` | — |
