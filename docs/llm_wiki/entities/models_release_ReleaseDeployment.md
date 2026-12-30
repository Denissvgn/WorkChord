# ReleaseDeployment

**Location:** `backend/app/models/release.py:166`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_release](../modules/models_release.md)

## Description

One deployment of a release to one environment, with its acceptance summary.

The row holds safe facts only: an environment name, the deployed source
revision, times, an opaque recovery-point reference and the digest of the
acceptance receipt. Raw receipts, files and credentials never reach it.
``deployment_key`` is derived from the environment, revision and deployed
time, so a retried submission of one deployment finds the same row.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `release_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('releases.id', ondelete='CASCADE'), nullable=False)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('projects.id', ondelete='CASCADE'), nullable=False, index=True)` | — |
| `deployment_key` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `environment` | `Mapped[str]` | `mapped_column(String(100), nullable=False)` | — |
| `source_revision` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `deployed_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |
| `downtime_seconds` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `recovery_point_reference` | `Mapped[Optional[str]]` | `mapped_column(String(200), nullable=True)` | — |
| `acceptance_decision` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `receipt_digest` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `recorded_via` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `release` | `Mapped['Release']` | `relationship('Release', back_populates='deployments')` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeployment (backend/app/models/release.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/delivery_evidence.py"]
    n4["backend/app/services/delivery_time_service.py"]
    n5["ReleaseDeploymentService._existing (backend/app/services/release_deployment_service.py)"]
    n6["ReleaseDeploymentService._replay (backend/app/services/release_deployment_service.py)"]
    n7["ReleaseDeploymentService._same_deployment (backend/app/services/release_deployment_service.py)"]
    n8["ReleaseDeploymentService.list_for_release (backend/app/services/release_deployment_service.py)"]
    n9["ReleaseDeploymentService.record (backend/app/services/release_deployment_service.py)"]
    n10["World.deploy (backend/tests/support/delivery_time_world.py)"]
    n11["deployment (backend/tests/test_delivery_evidence.py)"]
    n12["backend/tests/test_release_deployments.py"]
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
    click n0 "../modules/models_release.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/services_delivery_evidence.md"
    click n4 "../modules/delivery_time_service.md"
    click n5 "../modules/release_deployment_service.md"
    click n6 "../modules/release_deployment_service.md"
    click n7 "../modules/release_deployment_service.md"
    click n8 "../modules/release_deployment_service.md"
    click n9 "../modules/release_deployment_service.md"
    click n10 "../modules/delivery_time_world.md"
    click n11 "../modules/test_delivery_evidence.md"
    click n12 "../modules/test_release_deployments.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_release](../modules/models_release.md) | 0 | `acceptance_decision`, `created_at`, `deployed_at`, `deployment_key`, `downtime_seconds`, `environment`, `id`, `project_id`, `receipt_digest`, `recorded_via`, `recovery_point_reference`, `release` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `delivery_evidence` | import | [services_delivery_evidence](../modules/services_delivery_evidence.md) | — |
| `delivery_time_service` | import | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `ReleaseDeploymentService._existing` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._replay` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._same_deployment` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService.list_for_release` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService.record` | call | [release_deployment_service](../modules/release_deployment_service.md) | 1 |
| `ReleaseDeploymentService.record` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `World.deploy` | call | [delivery_time_world](../modules/delivery_time_world.md) | 1 |
| `deployment` | call | [test_delivery_evidence](../modules/test_delivery_evidence.md) | 1 |
| `test_release_deployments` | import | [test_release_deployments](../modules/test_release_deployments.md) | — |
