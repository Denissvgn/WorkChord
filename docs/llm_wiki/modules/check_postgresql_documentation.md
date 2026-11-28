# check_postgresql_documentation Module

**Path:** `scripts/ci/check_postgresql_documentation.py`

## Description

Fail closed when the PostgreSQL pre-cutover documentation drifts.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.ci_scope` | `POSTGRESQL_DOCUMENTS` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/ci_scope.py"]
    n1["scripts/ci/check_postgresql_documentation.py"]
    n1 --> n0
    click n0 "../modules/ci_scope.md"
    click n1 "../modules/check_postgresql_documentation.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ci_scope](../modules/ci_scope.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DocumentationContractError](../entities/DocumentationContractError.md) | 26 | `RuntimeError` | Raised when an operator-facing contract is incomplete or unsafe. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_read` | `(relative_path: Path) -> str` | — | — |
| `_require` | `(relative_path: Path, *snippets: str) -> None` | — | — |
| `_local_link_count` | `(relative_path: Path) -> int` | — | — |
| `check_documentation` | `() -> tuple[int, int]` | — | — |
| `main` | `() -> int` | — | — |
