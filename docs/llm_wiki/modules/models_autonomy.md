# autonomy Module

**Path:** `backend/app/models/autonomy.py`

## Description

WorkChord mirror models for autonomous topology and verification state.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `CheckConstraint`, `ForeignKey`, `Index`, `Integer`, `String`, `Text`, `UniqueConstraint`, `event`, `text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column`, `relationship` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/autonomy.py"]
    n3["backend/app/services/autonomy_work_package_service.py"]
    n4["backend/app/services/owner_acceptance.py"]
    n5["backend/app/services/snapshot_service.py"]
    n6["backend/app/services/supplier_limit_service.py"]
    n7["backend/app/services/task_brief_service.py"]
    n8["backend/app/utils/time.py"]
    n9["backend/tests/autonomy/test_autonomy_migrations.py"]
    n10["backend/tests/autonomy/test_work_package_service.py"]
    n11["backend/tests/test_owner_accepts_own_work.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n8
    n3 --> n2
    n3 --> n8
    n4 --> n2
    n5 --> n2
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n6 --> n8
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n9 --> n2
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n11 --> n2
    n11 --> n7
    n11 --> n8
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/models_autonomy.md"
    click n3 "../modules/autonomy_work_package_service.md"
    click n4 "../modules/owner_acceptance.md"
    click n5 "../modules/snapshot_service.md"
    click n6 "../modules/supplier_limit_service.md"
    click n7 "../modules/task_brief_service.md"
    click n8 "../modules/time.md"
    click n9 "../modules/test_autonomy_migrations.md"
    click n10 "../modules/test_work_package_service.md"
    click n11 "../modules/test_owner_accepts_own_work.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [autonomy_work_package_service](../modules/autonomy_work_package_service.md) |
| Inbound | [owner_acceptance](../modules/owner_acceptance.md) |
| Inbound | [snapshot_service](../modules/snapshot_service.md) |
| Inbound | [supplier_limit_service](../modules/supplier_limit_service.md) |
| Inbound | [task_brief_service](../modules/task_brief_service.md) |
| Inbound | [test_autonomy_migrations](../modules/test_autonomy_migrations.md) |
| Inbound | [test_work_package_service](../modules/test_work_package_service.md) |
| Inbound | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentAutonomyTopology](../entities/AgentAutonomyTopology.md) | 25 | `Base` | Applied secret-free topology projection; external receipts stay authoritative. |
| [AgentAutonomyTopologyMember](../entities/AgentAutonomyTopologyMember.md) | 71 | `Base` | Stable logical-key to actor mapping and non-secret runtime readiness. |
| [AgentWorkPackage](../entities/AgentWorkPackage.md) | 128 | `Base` | Package aggregation is separate from the mutable execution task. |
| [AgentVerificationRequirement](../entities/AgentVerificationRequirement.md) | 187 | `Base` | One independently claimable verifier slot with a fenced lifecycle. |
| [AgentVerificationEvent](../entities/AgentVerificationEvent.md) | 273 | `Base` | Append-only verifier-slot event projection. |
| [AgentObservationJob](../entities/AgentObservationJob.md) | 314 | `Base` | Restart-safe bounded observation/retention job projection. |
| [ImmutableAutonomyEventError](../entities/ImmutableAutonomyEventError.md) | 372 | `RuntimeError` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_reject_verification_event_mutation` | `(*_args: Any, **_kwargs: Any) -> None` | `@event.listens_for(AgentVerificationEvent, 'before_update')`, `@event.listens_for(AgentVerificationEvent, 'before_delete')` | — |
