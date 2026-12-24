# run_backend_checks Module

**Path:** `scripts/ci/run_backend_checks.py`

## Description

Run local checks against the candidate using the frozen backend environment.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `select_backend_tests` | `select` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CheckError](../entities/CheckError.md) | 18 | `Exception` | — |
| [HelperTestResult](../entities/HelperTestResult.md) | 132 | `unittest.TextTestResult` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `selected_paths` | `(root, base_ref, head)` | — | — |
| `parse_args` | `(argv)` | — | — |
| `check_paths` | `(backend, paths)` | — | — |
| `exit_status` | `(returncode)` | — | — |
| `run_pytest` | `(python, backend, env, paths, options)` | — | — |
| `run_pytest_session` | `(args)` | — | — |
| `run_helpers` | `()` | — | — |
| `run_checks` | `(root, args, options)` | — | — |
| `main` | `(argv)` | — | — |
