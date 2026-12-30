# test_run_backend_checks Module

**Path:** `scripts/ci/tests/test_run_backend_checks.py`

## Description

Exercise the local backend runner without installing dependencies.

## Imports

| Source | Symbols |
|--------|---------|
| `contextlib` | `contextlib` |
| `functools` | `functools` |
| `hashlib` | `hashlib` |
| `importlib.util` | `importlib.util` |
| `io` | `io` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `platform` | `platform` |
| `run_backend_checks` | `checks` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest`, `mock` |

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
| [ToolingCheckout](../entities/ToolingCheckout.md) | 23 | `unittest.TestCase` | — |
| [TestSelection](../entities/TestSelection.md) | 70 | `unittest.TestCase` | — |
| [TestExecution](../entities/TestExecution.md) | 112 | `unittest.TestCase` | — |
