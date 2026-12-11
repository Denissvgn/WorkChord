# ProjectMembership

**Location:** `backend/app/models/identity.py:61`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

_Auto-generated from `ProjectMembership` in `backend/app/models/identity.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `principal_id` | `Mapped[int]` | `mapped_column(ForeignKey('principals.id', ondelete='CASCADE'), primary_key=True)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(ForeignKey('projects.id', ondelete='CASCADE'), primary_key=True)` | — |
| `role` | `Mapped[str]` | `mapped_column(String(16), nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectMembership (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/project_access.py"]
    n4["project_member (backend/app/routers/identity.py)"]
    n5["backend/app/routers/task_domain.py"]
    n6["backend/app/services/agent_deletion.py"]
    n7["backend/app/services/discussion_service.py"]
    n8["backend/app/services/execution_planning_window.py"]
    n9["backend/app/services/identity_service.py"]
    n10["backend/app/services/manual_provenance_service.py"]
    n11["backend/app/services/task_domain_service.py"]
    n12["backend/tests/migrations/test_project_identity.py"]
    n13["test_review_and_delete_one_agent (backend/tests/test_agent_deletion.py)"]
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
    click n3 "../modules/app_project_access.md"
    click n4 "../modules/routers_identity.md"
    click n5 "../modules/routers_task_domain.md"
    click n6 "../modules/agent_deletion.md"
    click n7 "../modules/discussion_service.md"
    click n8 "../modules/execution_planning_window.md"
    click n9 "../modules/identity_service.md"
    click n10 "../modules/manual_provenance_service.md"
    click n11 "../modules/task_domain_service.md"
    click n12 "../modules/test_project_identity.md"
    click n13 "../modules/test_agent_deletion.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `created_at`, `principal_id`, `project_id`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `project_access` | import | [app_project_access](../modules/app_project_access.md) | — |
| `project_member` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `agent_deletion` | import | [agent_deletion](../modules/agent_deletion.md) | — |
| `discussion_service` | import | [discussion_service](../modules/discussion_service.md) | — |
| `execution_planning_window` | import | [execution_planning_window](../modules/execution_planning_window.md) | — |
| `identity_service` | import | [identity_service](../modules/identity_service.md) | — |
| `manual_provenance_service` | import | [manual_provenance_service](../modules/manual_provenance_service.md) | — |
| `task_domain_service` | import | [task_domain_service](../modules/task_domain_service.md) | — |
| `test_project_identity` | import | [test_project_identity](../modules/test_project_identity.md) | — |
| `test_review_and_delete_one_agent` | call | [test_agent_deletion](../modules/test_agent_deletion.md) | 2 |

> References: showing 12 of 70 logical references; 58 omitted by the 12-row generated summary limit.
