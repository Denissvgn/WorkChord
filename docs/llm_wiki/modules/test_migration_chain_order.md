# test_migration_chain_order Module

**Path:** `backend/tests/migrations/test_migration_chain_order.py`

## Description

Migration file numbers follow the Alembic chain, so the highest number on disk is the head.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `alembic.script` | `ScriptDirectory` |
| `app.services.upgrade_service` | `alembic_config` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/upgrade_service.py"]
    n1["backend/tests/migrations/test_migration_chain_order.py"]
    n1 --> n0
    click n0 "../modules/upgrade_service.md"
    click n1 "../modules/test_migration_chain_order.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [upgrade_service](../modules/upgrade_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_file_name` | `(script: ScriptDirectory, revision: str) -> str` | — | — |
| `_file_number` | `(path: Path) -> int` | — | — |
| `_parents` | `(down_revision: str \| tuple[str, ...] \| None) -> tuple[str, ...]` | — | — |
| `_parent_numbers` | `(script: ScriptDirectory, revision) -> tuple[int, Path] \| None` | — | Return the number and path of the highest-numbered parent of a revision, or None for a base. |
| `_out_of_order` | `(script: ScriptDirectory) -> dict[str, tuple[Path, int, Path]]` | — | Map each revision numbered at or below its own parent to (path, parent number, parent path). |
| `chain_problems` | `(script: ScriptDirectory) -> list[str]` | — | Return human-readable problems naming the offending migration files; empty means healthy. |
| `_live_script` | `() -> ScriptDirectory` | — | — |
| `_copy_versions` | `(tmp_path: Path) -> None` | — | — |
| `_write_probe` | `(directory: Path, number: int, down_revision: str, label: str) -> str` | — | Write a probe migration with the given number and parent; return its file name. |
| `test_migration_chain_numbers_follow_the_head` | `() -> None` | — | — |
| `test_valid_next_migration_passes` | `(tmp_path: Path) -> None` | — | — |
| `test_new_file_numbered_below_head_fails_with_its_name` | `(tmp_path: Path) -> None` | — | — |
| `test_second_head_fails_with_both_file_names` | `(tmp_path: Path) -> None` | — | — |
