# test_backend_lock_files Module

**Path:** `backend/tests/test_backend_lock_files.py`

## Description

The exported backend lock files pin exactly what uv.lock resolves, without running uv.

## Imports

| Source | Symbols |
|--------|---------|
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `tomllib` | `tomllib` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalized` | `(name)` | — | — |
| `resolved_versions` | `(uv_lock_text)` | — | Every version uv.lock resolves, by normalized package name. |
| `lock_problems` | `(lock_text, versions, expected_command)` | — | Why an exported lock file no longer matches uv.lock; each reason names the command that regenerates it. |
| `test_exported_lock_file_matches_uv_lock` | `(name, command)` | `@pytest.mark.parametrize('name,command', EXPORTS.items())` | — |
| `test_a_pin_that_uv_lock_does_not_hold_fails_with_the_regenerate_command` | `(tmp_path)` | — | — |
| `test_a_pin_missing_from_uv_lock_fails` | `()` | — | — |
| `test_a_changed_header_command_fails` | `()` | — | — |
