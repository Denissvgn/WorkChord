# ci_scope Module

**Path:** `backend/app/ci_scope.py`

## Description

Documentation scope shared by the CI job and the installed publisher.

## Imports

| Source | Symbols |
|--------|---------|
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path`, `PurePosixPath` |
| `subprocess` | `subprocess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/ci_scope.py"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["scripts/ci/check_postgresql_documentation.py"]
    n3["scripts/ci/classify_change_scope.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/ci_scope.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/check_postgresql_documentation.md"
    click n3 "../modules/classify_change_scope.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_ci](../modules/iteration_ci.md) |
| Inbound | [check_postgresql_documentation](../modules/check_postgresql_documentation.md) |
| Inbound | [classify_change_scope](../modules/classify_change_scope.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `documentation_path` | `(path: str) -> bool` | — | — |
| `inventory_documents` | `(content: bytes) -> frozenset[str]` | — | — |
| `docs_only` | `(paths: list[str], checked: frozenset[str]) -> bool` | — | — |
| `changed_paths` | `(base: str, head: str, root: Path) -> list[str]` | — | — |
