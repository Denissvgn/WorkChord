# supplier_accounts Module

**Path:** `backend/app/routers/supplier_accounts.py`

## Description

Supplier accounts: agent quota measurements, admin commands and reads for operators and PM agents.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.models.agent` | `AgentActor` |
| `app.routers.agent` | `get_agent_actor`, `require_agent_scopes` |
| `app.schemas.supplier_quota` | `AgentQuotaCoverage`, `AgentQuotaRepair`, `SupplierAccountCreate`, `SupplierAccountMerge`, `SupplierAccountResponse`, `SupplierAccountUpdate`, `SupplierCapacity`, `SupplierCapacityRead`, `SupplierActorLink`, `SupplierAllocationSet`, `SupplierCorrectionCreate`, `SupplierCostLimits`, `SupplierLedgerPage`, `SupplierMeasurementResponse`, `SupplierModelSettingUpdate`, `SupplierObservationCreate`, `SupplierQuotaMeasurement`, `SupplierResolution`, `SupplierRunAttribution`, `SupplierRunPage`, `SupplierTrainingReceipt`, `SupplierWindowUpdate` |
| `app.services.quota_coverage` | `QuotaCoverageService` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `QUOTA_REPORT_SCOPES`, `SupplierQuotaError`, `SupplierQuotaService`, `quota_report_scope_refusal`, `read_access`, `require_admin` |
| `app.services.supplier_run_service` | `SupplierRunService` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query`, `Request`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Literal`, `NoReturn`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/routers/agent.py"]
    n4["backend/app/routers/supplier_accounts.py"]
    n5["backend/app/schemas/supplier_quota.py"]
    n6["backend/app/services/quota_coverage.py"]
    n7["backend/app/services/supplier_capacity_service.py"]
    n8["backend/app/services/supplier_limit_service.py"]
    n9["backend/app/services/supplier_quota_service.py"]
    n10["backend/app/services/supplier_run_service.py"]
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n2 --> n0
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n6 --> n2
    n6 --> n5
    n6 --> n9
    n7 --> n2
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n8 --> n2
    n8 --> n6
    n8 --> n9
    n9 --> n2
    n9 --> n5
    n9 --> n6
    n9 --> n8
    n9 --> n10
    n10 --> n2
    n10 --> n5
    n10 --> n6
    n10 --> n7
    n10 --> n8
    n10 --> n9
    click n0 "../modules/app_database.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/supplier_accounts.md"
    click n5 "../modules/schemas_supplier_quota.md"
    click n6 "../modules/quota_coverage.md"
    click n7 "../modules/supplier_capacity_service.md"
    click n8 "../modules/supplier_limit_service.md"
    click n9 "../modules/supplier_quota_service.md"
    click n10 "../modules/supplier_run_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [routers_agent](../modules/routers_agent.md) |
| Outbound | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |
| Outbound | [quota_coverage](../modules/quota_coverage.md) |
| Outbound | [supplier_capacity_service](../modules/supplier_capacity_service.md) |
| Outbound | [supplier_limit_service](../modules/supplier_limit_service.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |
| Outbound | [supplier_run_service](../modules/supplier_run_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Database](../entities/supplier_accounts_Database.md) | Type alias | 49 | `Annotated[AsyncSession, Depends(get_db, scope='function')]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_refuse` | `(exc: Exception) -> NoReturn` | — | — |
| `_refuse_quota_scope` | `(_exc: Exception) -> NoReturn` | — | Refuse a measurement before its body is read with the service's own refusal and next step. |
| `_access` | `(request: Request) -> str` | — | — |
| `_admin` | `(request: Request) -> None` | — | — |
| `record_supplier_quota_measurement` | *(async)* `(data: SupplierQuotaMeasurement, actor: Annotated[AgentActor, Depends(get_agent_actor)], db: Database)` | `@router.post('/agent/supplier-quota/measurements', response_model=SupplierMeasurementResponse, dependencies=[Depends(require_agent_scopes(*QUOTA_REPORT_SCOPES, on_refusal=_refuse_quota_scope))])` | Record the weekly windows the agent's harness shows (percent used, reset time) and any session limit. |
| `list_supplier_accounts` | *(async)* `(request: Request, db: Database)` | `@router.get('/supplier-accounts', response_model=list[SupplierAccountResponse])` | Every supplier account with its windows (used, remaining, reset time, source, age, stale) and actors. |
| `resolve_supplier_account` | *(async)* `(request: Request, db: Database, actor_id: Optional[int] = Query(default=None, gt=0), catalog_key: Optional[str] = Query(default=None, min_length=1, max_length=120))` | `@router.get('/supplier-accounts/resolve', response_model=SupplierResolution)` | The one account an actor or catalog model draws on, or why none (not set, ambiguous, local model). |
| `create_supplier_account` | *(async)* `(data: SupplierAccountCreate, db: Database)` | `@router.post('/supplier-accounts', response_model=SupplierAccountResponse, status_code=status.HTTP_201_CREATED, dependencies=[Admin])` | Create an account; API accounts need the month limit a person sets and its currency. |
| `quota_coverage` | *(async)* `(db: Database)` | `@router.get('/supplier-accounts/coverage', response_model=list[AgentQuotaCoverage])` | Review all actors, unresolved bindings and elapsed local work without changing assignments. |
| `repair_quota_coverage` | *(async)* `(actor_id: int, data: AgentQuotaRepair, db: Database)` | `@router.put('/supplier-accounts/coverage/{actor_id}', response_model=AgentQuotaCoverage, dependencies=[Admin])` | — |
| `get_supplier_account` | *(async)* `(account_id: int, request: Request, db: Database)` | `@router.get('/supplier-accounts/{account_id}', response_model=SupplierAccountResponse)` | — |
| `update_supplier_account` | *(async)* `(account_id: int, data: SupplierAccountUpdate, db: Database)` | `@router.patch('/supplier-accounts/{account_id}', response_model=SupplierAccountResponse, dependencies=[Admin])` | Rename an account, change its defaults or billing day, or disable it. |
| `update_supplier_window` | *(async)* `(account_id: int, window_key: str, data: SupplierWindowUpdate, db: Database)` | `@router.patch('/supplier-accounts/{account_id}/windows/{window_key}', response_model=SupplierAccountResponse, dependencies=[Admin])` | Set an API month limit or a window's catalog keys; declares a subscription sub-limit window if missing. |
| `record_supplier_observation` | *(async)* `(account_id: int, data: SupplierObservationCreate, db: Database)` | `@router.post('/supplier-accounts/{account_id}/observations', response_model=SupplierAccountResponse, dependencies=[Admin])` | Enter an observed used or remaining amount when no agent can measure it. |
| `record_supplier_correction` | *(async)* `(account_id: int, data: SupplierCorrectionCreate, db: Database)` | `@router.post('/supplier-accounts/{account_id}/corrections', response_model=SupplierAccountResponse, dependencies=[Admin])` | Correct the amount used, with a reason and optionally the run it concerns. |
| `link_supplier_actor` | *(async)* `(account_id: int, actor_id: int, db: Database, data: Optional[SupplierActorLink] = None)` | `@router.put('/supplier-accounts/{account_id}/actors/{actor_id}', response_model=SupplierAccountResponse, dependencies=[Admin])` | — |
| `unlink_supplier_actor` | *(async)* `(account_id: int, actor_id: int, db: Database, expected_revision: Optional[int] = Query(default=None, ge=1))` | `@router.delete('/supplier-accounts/{account_id}/actors/{actor_id}', response_model=SupplierAccountResponse, dependencies=[Admin])` | Unlink an agent and return it to day-based planning. |
| `list_supplier_allocations` | *(async)* `(account_id: int, request: Request, db: Database)` | `@router.get('/supplier-accounts/{account_id}/allocations', response_model=SupplierCostLimits)` | An API account's month total, spent and reserved, and each agent's allocation; percentages for planning readers. |
| `set_supplier_allocation` | *(async)* `(account_id: int, actor_id: int, data: SupplierAllocationSet, db: Database)` | `@router.put('/supplier-accounts/{account_id}/allocations/{actor_id}', response_model=SupplierAccountResponse, dependencies=[Admin])` | Set an API agent's share of the total. A person with admin authority only; raising it needs a reason. |
| `remove_supplier_allocation` | *(async)* `(account_id: int, actor_id: int, db: Database, expected_revision: Optional[int] = Query(default=None, ge=1), reason: Optional[str] = Query(default=None, min_length=1, max_length=2000))` | `@router.delete('/supplier-accounts/{account_id}/allocations/{actor_id}', response_model=SupplierAccountResponse, dependencies=[Admin])` | Remove an agent's allocation: it gets no API work until it has one again. |
| `merge_supplier_accounts` | *(async)* `(account_id: int, data: SupplierAccountMerge, db: Database)` | `@router.post('/supplier-accounts/{account_id}/merge', response_model=SupplierAccountResponse, dependencies=[Admin])` | Move every agent of the source account to this account and disable the source. |
| `list_supplier_ledger` | *(async)* `(account_id: int, request: Request, db: Database, before_id: Optional[int] = Query(default=None, gt=0), limit: int = Query(default=50, ge=1, le=200))` | `@router.get('/supplier-accounts/{account_id}/ledger', response_model=SupplierLedgerPage)` | Ledger entries, newest first; PM agents see entries without the principal. |
| `list_supplier_runs` | *(async)* `(account_id: int, request: Request, db: Database, before_id: Optional[int] = Query(default=None, gt=0), limit: int = Query(default=50, ge=1, le=200), flag: Optional[Literal['none', 'unmeasured', 'unreported', 'partial', 'unconvertible']] = Query(default=None))` | `@router.get('/supplier-accounts/{account_id}/runs', response_model=SupplierRunPage)` | What each run charged, newest first: estimate, measurements around it, booked total, basis and flag. |
| `record_supplier_run_attribution` | *(async)* `(account_id: int, run_id: int, data: SupplierRunAttribution, db: Database)` | `@router.put('/supplier-accounts/{account_id}/runs/{run_id}/attribution', response_model=SupplierTrainingReceipt, dependencies=[Admin])` | Attach a trusted supervisor's session totals to a settled subscription run, once. |
| `set_supplier_model` | *(async)* `(account_id: int, catalog_key: str, data: SupplierModelSettingUpdate, db: Database)` | `@router.put('/supplier-accounts/{account_id}/models/{catalog_key}', response_model=SupplierCapacity, dependencies=[Admin])` | Set or clear a model's person weight (units per planned hour) and target utilization on an account. |
| `read_supplier_capacity` | *(async)* `(request: Request, db: Database, account_id: Optional[int] = Query(default=None, gt=0), catalog_key: Optional[str] = Query(default=None, min_length=1, max_length=120), actor_id: Optional[int] = Query(default=None, gt=0))` | `@router.get('/supplier-capacity', response_model=SupplierCapacityRead)` | What each model, and each agent bound to it, can still take, with every input of the calculation. |
