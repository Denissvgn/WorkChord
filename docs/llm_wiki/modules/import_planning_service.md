# import_planning_service Module

**Path:** `backend/app/services/import_planning_service.py`

## Description

Coherent, read-only planning observations for bounded JSON imports.

JSON import observations resolve all existing affected iteration revisions, check read coherence and bounded header size, and include a canonical file digest. They never create rows, advance revisions or grant access.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.commands` | `PlanningConflict` |
| `app.models.iteration` | `Iteration` |
| `app.services.planning_input_context` | `affected_iteration_ids` |
| `hashlib` | `hashlib` |
| `json` | `json`, `json` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/models/iteration.py"]
    n3["backend/app/routers/export.py"]
    n4["backend/app/services/import_planning_service.py"]
    n5["backend/app/services/import_review_service.py"]
    n6["backend/app/services/planning_input_context.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n6
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n6 --> n0
    n6 --> n1
    n6 --> n2
    click n0 "../modules/app_authority.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/models_iteration.md"
    click n3 "../modules/export.md"
    click n4 "../modules/import_planning_service.md"
    click n5 "../modules/import_review_service.md"
    click n6 "../modules/planning_input_context.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [export](../modules/export.md) |
| Inbound | [import_review_service](../modules/import_review_service.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_iteration](../modules/models_iteration.md) |
| Outbound | [planning_input_context](../modules/planning_input_context.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `import_file_sha256` | `(data)` | — | Digest of the canonical JSON form of one import file. |
| `import_scope_revisions` | *(async)* `(db, iteration_id, data)` | — | Current revision of every iteration an import of this file reserves, under the caller's authority. |
| `observe_import_planning` | *(async)* `(db, iteration_id, data)` | — | — |
