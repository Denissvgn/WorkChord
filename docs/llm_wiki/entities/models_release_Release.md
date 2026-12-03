# Release

**Location:** `backend/app/models/release.py:62`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_release](../modules/models_release.md)

## Description

Lightweight shipping record scoped to one project.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `description` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('projects.id', ondelete='CASCADE'), nullable=False, index=True)` | — |
| `status` | `Mapped[str]` | `mapped_column(String(50), default=ReleaseStatus.PLANNED.value, nullable=False, index=True)` | — |
| `target_date` | `Mapped[Optional[date]]` | `mapped_column(Date, nullable=True, index=True)` | — |
| `shipped_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `version` | `Mapped[Optional[str]]` | `mapped_column(String(100), nullable=True)` | — |
| `environment` | `Mapped[Optional[str]]` | `mapped_column(String(100), nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `archived_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `archive_reason` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `archived_by_principal_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('principals.id', ondelete='SET NULL'), nullable=True)` | — |
| `superseded_by_release_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('releases.id', ondelete='SET NULL'), nullable=True)` | — |
| `project` | `Mapped['Project']` | `relationship('Project', back_populates='releases')` | — |
| `tasks` | `Mapped[list['Task']]` | `relationship('Task', secondary=release_tasks, order_by='Task.sort_order, Task.id')` | — |
| `external_links` | `Mapped[list['ExternalLink']]` | `relationship('ExternalLink', primaryjoin=lambda: and_(Release.id == foreign(ExternalLink.entity_id), ExternalLink.entity_type == 'release'), order_by='ExternalLink.created_at, ExternalLink.id', viewonly=True)` | — |
| `deployments` | `Mapped[list['ReleaseDeployment']]` | `relationship('ReleaseDeployment', back_populates='release', order_by='(ReleaseDeployment.deployed_at.desc(), ReleaseDeployment.id.desc())', cascade='all, delete-orphan', passive_deletes=True)` | — |
| `history` | `Mapped[list['ReleaseHistoryEntry']]` | `relationship('ReleaseHistoryEntry', order_by='ReleaseHistoryEntry.created_at, ReleaseHistoryEntry.id', cascade='all, delete-orphan', passive_deletes=True)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `is_eligible` | `() -> bool` | `@property` | Whether automation may select this release by its project and version. |
| `task_ids` | `() -> list[int]` | `@property` | Return linked task IDs for response schemas and future service code. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Release (backend/app/models/release.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/project.py"]
    n4["backend/app/services/external_link_service.py"]
    n5["ReleaseDeploymentService._existing (backend/app/services/release_deployment_service.py)"]
    n6["ReleaseDeploymentService._release (backend/app/services/release_deployment_service.py)"]
    n7["ReleaseDeploymentService._replay (backend/app/services/release_deployment_service.py)"]
    n8["ReleaseDeploymentService._same_deployment (backend/app/services/release_deployment_service.py)"]
    n9["ReleaseDeploymentService.list_for_release (backend/app/services/release_deployment_service.py)"]
    n10["ReleaseDeploymentService.record (backend/app/services/release_deployment_service.py)"]
    n11["ReleaseService._assess_move (backend/app/services/release_service.py)"]
    n12["ReleaseService._emit_release_shipped_events (backend/app/services/release_service.py)"]
    n13["ReleaseService._emit_update_events (backend/app/services/release_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_release.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/models_project.md"
    click n4 "../modules/external_link_service.md"
    click n5 "../modules/release_deployment_service.md"
    click n6 "../modules/release_deployment_service.md"
    click n7 "../modules/release_deployment_service.md"
    click n8 "../modules/release_deployment_service.md"
    click n9 "../modules/release_deployment_service.md"
    click n10 "../modules/release_deployment_service.md"
    click n11 "../modules/release_service.md"
    click n12 "../modules/release_service.md"
    click n13 "../modules/release_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_release](../modules/models_release.md) | 2 | `archive_reason`, `archived_at`, `archived_by_principal_id`, `created_at`, `deployments`, `description`, `environment`, `external_links`, `history`, `id`, `name`, `project` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `project` | import | [models_project](../modules/models_project.md) | — |
| `external_link_service` | import | [external_link_service](../modules/external_link_service.md) | — |
| `ReleaseDeploymentService._existing` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._release` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._replay` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._same_deployment` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService.list_for_release` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService.record` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseService._assess_move` | type_reference | [release_service](../modules/release_service.md) | — |
| `ReleaseService._emit_release_shipped_events` | type_reference | [release_service](../modules/release_service.md) | — |
| `ReleaseService._emit_update_events` | type_reference | [release_service](../modules/release_service.md) | — |

> References: showing 12 of 50 logical references; 38 omitted by the 12-row generated summary limit.
