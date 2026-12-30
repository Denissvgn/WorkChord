# run_backend_checks Module

**Path:** `scripts/ci/run_backend_checks.py`

## Description

Run local checks against the candidate using the frozen backend environment.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `platform` | `platform` |
| `postgresql_usage` | `OPENED` |
| `pytest` | `pytest` |
| `select_backend_tests` | `select` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `time` |
| `unittest` | `unittest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 3 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CheckError](../entities/CheckError.md) | 22 | `Exception` | — |
| [HelperTestResult](../entities/HelperTestResult.md) | 181 | `unittest.TextTestResult` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `selected_paths` | `(root, base_ref, head)` | — | — |
| `parse_args` | `(argv)` | — | — |
| `check_paths` | `(backend, paths)` | — | — |
| `exit_status` | `(returncode)` | — | — |
| `run_pytest` | `(python, backend, env, paths, options)` | — | — |
| `coverage_notes` | `(stats, succeeded, postgresql_url)` | — | Say what the counts alone do not: that no test ran, and whether PostgreSQL tests did. |
| `run_pytest_session` | `(args)` | — | — |
| `run_helpers` | `(counts_file = None)` | — | — |
| `this_platform` | `()` | — | — |
| `present_tools` | `(env)` | — | — |
| `narrowing` | `(paths, options, env)` | — | What can keep a test of a listed file from running. The number of workers cannot. |
| `clean` | `(root)` | — | — |
| `recorded` | `(root, args, options, paths, env, run)` | — | Run ``run`` and write where, on what and how it ran, with a digest of every report it left. |
| `prepare_environment` | `(backend, root, scratch)` | — | Install the backend of ``root`` from its frozen lockfile. Return its Python and the variables for a run. |
| `run_check_plan` | `(argv)` | — | Run check_plan.py of this checkout in its own backend environment, from the caller's folder. |
| `run_checks` | `(root, args, options)` | — | — |
| `main` | `(argv)` | — | — |
