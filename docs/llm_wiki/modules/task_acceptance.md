# task_acceptance Module

**Path:** `backend/app/models/task_acceptance.py`

## Description

Read the provenance of an independent verdict against the current task episode.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentIdempotencyRecord`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_observation` | `DeliveryObservation` |
| `app.models.identity` | `LOCAL_PROFILE_ISSUER`, `IdentitySubject`, `Principal`, `PrincipalProfileLink` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.sql_semantics` | `json_text_field` |
| `sqlalchemy` | `String`, `and_`, `case`, `cast`, `false`, `func`, `or_`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/__init__.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/delivery_observation.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/models/task_acceptance.py"]
    n5["backend/app/models/task_brief.py"]
    n6["backend/app/services/task_approval_service.py"]
    n7["backend/app/services/task_detail_service.py"]
    n8["backend/app/services/task_review_projection.py"]
    n9["backend/app/services/work_metrics.py"]
    n10["backend/app/sql_semantics.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n2 --> n1
    n2 --> n5
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n10
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n7 --> n1
    n7 --> n4
    n7 --> n6
    n7 --> n10
    n8 --> n4
    n8 --> n5
    n9 --> n4
    click n0 "../modules/models___init__.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/delivery_observation.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/task_acceptance.md"
    click n5 "../modules/models_task_brief.md"
    click n6 "../modules/task_approval_service.md"
    click n7 "../modules/task_detail_service.md"
    click n8 "../modules/task_review_projection.md"
    click n9 "../modules/services_work_metrics.md"
    click n10 "../modules/sql_semantics.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [task_approval_service](../modules/task_approval_service.md) |
| Inbound | [task_detail_service](../modules/task_detail_service.md) |
| Inbound | [task_review_projection](../modules/task_review_projection.md) |
| Inbound | [services_work_metrics](../modules/services_work_metrics.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [delivery_observation](../modules/delivery_observation.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_task_brief](../modules/models_task_brief.md) |
| Outbound | [sql_semantics](../modules/sql_semantics.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_principal_profile` | `(principal_id, owner)` | — | Look up the local subject or signed-in person's linked profile for identity comparison. |
| `reviewer_contributed` | `(task, principal_id, profile_id)` | — | Compare current execution and progress, using historical local attribution when needed. |
| `_independent_verdict` | `(task, review)` | — | — |
| `_accepted_episode` | `(task, review)` | — | — |
| `qualifying_acceptance` | `(task, review, *, independent_only)` | — | — |
| `current_acceptance` | `(task)` | — | The task's recorded acceptance of its current version, whatever its evidence. |
| `acceptance_exists` | `(task, *, independent_only = False)` | — | Recorded acceptance, or with ``independent_only`` a current independent verdict behind it. |
