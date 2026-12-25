# quota_coverage Module

**Path:** `backend/app/services/quota_coverage.py`

## Description

One reviewed quota decision for registration, planning, dispatch and run start.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun`, `TaskEvent` |
| `app.models.supplier_quota` | `SupplierAccount` |
| `app.schemas.supplier_quota` | `AgentQuotaRepair`, `AgentQuotaSource`, `QuotaMode`, `SupplierActorLink` |
| `app.services.operating_teams` | `teams_required` |
| `app.services.supplier_quota_service` | `SupplierQuotaService`, `lock_actors`, `lock_supplier_account`, `require_admin` |
| `app.utils.time` | `utc_now` |
| `collections` | `defaultdict` |
| `dataclasses` | `dataclass` |
| `functools` | `cached_property` |
| `hashlib` | `sha256` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.orm` | `contains_eager` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/quota_coverage.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/quota_coverage.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (16) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Coverage](../entities/Coverage.md) | 24 | — | — |
| [_Snapshot](../entities/Snapshot.md) | 38 | — | — |
| [QuotaCoverageService](../entities/QuotaCoverageService.md) | 166 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `runs_free_locally` | `(actor: AgentActor, entry: AgentModelCatalogEntry \| None) -> bool` | — | Whether the approved local source covers this model; a mixed agent without a bound model needs its account. |
| `_snapshots` | *(async)* `(db, actor_id = None, *, lock = False, replacement = None, actor_ids = None, directory_only = False) -> list[_Snapshot]` | — | Take actor locks before account locks, in the same order as account moves. |
| `coverage_by_actor` | *(async)* `(db, actor_ids)` | — | — |
| `resolve_coverage` | *(async)* `(db, actor_id: int, binding_id: int \| None = None, *, lock = False) -> Coverage` | — | — |
| `coverage_required` | *(async)* `(db, actor)` | — | — |
| `_refuse` | `(reason: str) -> None` | — | — |
| `require_coverage` | *(async)* `(db, actor_id: int, binding_id: int \| None = None, *, strict = False) -> Coverage` | — | — |
| `guard_account_removal` | *(async)* `(db, actor: AgentActor) -> None` | — | Called under the account lock before disabling an account or detaching an actor. |
