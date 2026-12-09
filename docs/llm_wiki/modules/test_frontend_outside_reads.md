# test_frontend_outside_reads Module

**Path:** `scripts/ci/tests/test_frontend_outside_reads.py`

## Description

Fail early when a frontend test reads a repository file outside frontend/ that CI does not carry.

The CI scratch copy holds frontend/ and the files in scripts/ci/shared_frontend_files.json only. A test
that resolves a path above frontend/ (``resolve(process.cwd(), '../config/x.json')`` or
``resolve(__dirname, '../../../config/x.json')``) passes on a developer machine and fails there unless the
file is on that list.

## Imports

| Source | Symbols |
|--------|---------|
| `pathlib` | `Path` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `run_disposable_checks` | `checks` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FrontendOutsideReads](../entities/FrontendOutsideReads.md) | 87 | `unittest.TestCase` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `outside_reads` | `(frontend: Path) -> list[tuple[str, int, str]]` | — | Return (file, line, repository-relative path) for each path that leaves frontend/. |
| `_resolve` | `(base: str, parts: list[str]) -> str \| None` | — | — |
| `unshared` | `(reads, shared) -> list[tuple[str, int, str]]` | — | — |
