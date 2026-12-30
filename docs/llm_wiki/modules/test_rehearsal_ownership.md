# test_rehearsal_ownership Module

**Path:** `backend/tests/test_rehearsal_ownership.py`

## Description

Isolation cannot adopt operator paths, names, architectures or unrelated resources.

## Imports

| Source | Symbols |
|--------|---------|
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `scripts.server` | `isolated_rehearsal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `owned_root` | `()` | `@pytest.fixture` | — |
| `refusal` | `(message)` | — | — |
| `test_prepare_refuses_existing_and_operator_paths` | `(owned_root, monkeypatch)` | — | — |
| `test_a_path_with_a_space_is_refused_before_anything_is_created_or_started` | `(owned_root, monkeypatch)` | — | — |
| `test_platform_and_fixed_external_names_fail_before_launch` | `(owned_root, monkeypatch)` | — | — |
| `test_cleanup_removes_only_matching_identities_and_keeps_failure_evidence` | `(tmp_path, monkeypatch)` | — | — |
