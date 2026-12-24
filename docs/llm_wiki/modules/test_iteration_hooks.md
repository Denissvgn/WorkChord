# test_iteration_hooks Module

**Path:** `backend/tests/test_iteration_hooks.py`

## Description

Drive committed repository hooks through the installed CLI and local Git provider.

## Imports

| Source | Symbols |
|--------|---------|
| `fcntl` | `fcntl`, `fcntl` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `shlex` | `shlex` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `time` | `time` |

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
| [Fixture](../entities/Fixture.md) | 79 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `commit` | `(repo, message)` | — | — |
| `hook` | `(name, *, writer = None, ordered = False, after = (), timeout = 5, image = None)` | — | — |
| `finish` | `(process, code = 0)` | — | — |
| `wait_until` | `(predicate)` | — | — |
| `record` | `(row)` | — | — |
| `test_concurrent_candidates_respect_writers_stack_and_host_capacity` | `(tmp_path)` | — | — |
| `test_process_group_cleanup_and_writer_retry` | `(tmp_path, how)` | `@pytest.mark.parametrize('how', ['timeout', 'interrupt'])` | — |
| `test_exact_native_receipts_invalidation_and_failed_evidence` | `(tmp_path)` | — | — |
| `test_moved_target_and_dirty_shared_checkout_hold` | `(tmp_path)` | — | — |
| `test_image_reuse_binds_inspected_id_and_actual_run_arguments` | `(tmp_path)` | — | — |
| `test_active_host_budget_and_unsatisfied_stack_hold_without_running_side_effect` | `(tmp_path)` | — | — |
| `test_waiting_writer_leaves_capacity_for_independent_readers` | `(tmp_path)` | — | — |
