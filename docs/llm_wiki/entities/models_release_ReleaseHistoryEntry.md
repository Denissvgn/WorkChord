# ReleaseHistoryEntry

**Location:** `backend/app/models/release.py:228`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_release](../modules/models_release.md)

## Description

One recorded change to where a release lives or whether it is still eligible.

The entry names the projects involved and who recorded it, so a moved or
archived release can always be traced back to the decision.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `release_id` | `Mapped[int]` | `mapped_column(ForeignKey('releases.id', ondelete='CASCADE'), nullable=False)` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(32), nullable=False)` | — |
| `from_project_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `to_project_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `reason` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `details` | `Mapped[dict]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `recorded_by_principal_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('principals.id', ondelete='SET NULL'), nullable=True)` | — |
| `recorded_by_actor_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'), nullable=True)` | — |
| `source` | `Mapped[Optional[str]]` | `mapped_column(String(32), nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseHistoryEntry (backend/app/models/release.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["ReleaseService.archive (backend/app/services/release_service.py)"]
    n4["ReleaseService.move (backend/app/services/release_service.py)"]
    n5["backend/tests/migrations/test_release_move_archive_migration.py"]
    n6["backend/tests/test_release_move_archive.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/models_release.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/release_service.md"
    click n4 "../modules/release_service.md"
    click n5 "../modules/test_release_move_archive_migration.md"
    click n6 "../modules/test_release_move_archive.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_release](../modules/models_release.md) | 0 | `created_at`, `details`, `from_project_id`, `id`, `kind`, `reason`, `recorded_by_actor_id`, `recorded_by_principal_id`, `release_id`, `source`, `to_project_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `ReleaseService.archive` | call | [release_service](../modules/release_service.md) | 1 |
| `ReleaseService.move` | call | [release_service](../modules/release_service.md) | 1 |
| `test_release_move_archive_migration` | import | [test_release_move_archive_migration](../modules/test_release_move_archive_migration.md) | — |
| `test_release_move_archive` | import | [test_release_move_archive](../modules/test_release_move_archive.md) | — |
