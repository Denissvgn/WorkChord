# WorkspaceMembership

**Location:** `backend/app/models/identity.py:36`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

_Auto-generated from `WorkspaceMembership` in `backend/app/models/identity.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `principal_id` | `Mapped[int]` | `mapped_column(ForeignKey('principals.id', ondelete='CASCADE'), primary_key=True)` | — |
| `role` | `Mapped[str]` | `mapped_column(String(16), nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |
| `granted_by_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT', name='fk_workspace_memberships_granted_by_principal_id'))` | — |
| `granted_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkspaceMembership (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["bootstrap (backend/app/routers/identity.py)"]
    n4["claim_admin (backend/app/routers/identity.py)"]
    n5["workspace_member (backend/app/routers/identity.py)"]
    n6["backend/app/routers/task_domain.py"]
    n7["backend/app/services/admin_elevation.py"]
    n8["backend/app/services/discussion_service.py"]
    n9["backend/app/services/execution_planning_window.py"]
    n10["backend/app/services/identity_service.py"]
    n11["backend/app/services/review_evidence.py"]
    n12["backend/app/services/task_domain_service.py"]
    n13["backend/tests/test_admin_key_break_glass.py"]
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
    click n0 "../modules/models_identity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/routers_identity.md"
    click n4 "../modules/routers_identity.md"
    click n5 "../modules/routers_identity.md"
    click n6 "../modules/routers_task_domain.md"
    click n7 "../modules/admin_elevation.md"
    click n8 "../modules/discussion_service.md"
    click n9 "../modules/execution_planning_window.md"
    click n10 "../modules/identity_service.md"
    click n11 "../modules/services_review_evidence.md"
    click n12 "../modules/task_domain_service.md"
    click n13 "../modules/test_admin_key_break_glass.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `created_at`, `granted_at`, `granted_by_principal_id`, `principal_id`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `bootstrap` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `claim_admin` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `workspace_member` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `admin_elevation` | import | [admin_elevation](../modules/admin_elevation.md) | — |
| `discussion_service` | import | [discussion_service](../modules/discussion_service.md) | — |
| `execution_planning_window` | import | [execution_planning_window](../modules/execution_planning_window.md) | — |
| `identity_service` | import | [identity_service](../modules/identity_service.md) | — |
| `review_evidence` | import | [services_review_evidence](../modules/services_review_evidence.md) | — |
| `task_domain_service` | import | [task_domain_service](../modules/task_domain_service.md) | — |
| `test_admin_key_break_glass` | import | [test_admin_key_break_glass](../modules/test_admin_key_break_glass.md) | — |

> References: showing 12 of 55 logical references; 43 omitted by the 12-row generated summary limit.
