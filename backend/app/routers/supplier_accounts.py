"""Supplier accounts: agent quota measurements, admin commands and reads for operators and PM agents."""

from typing import Annotated, Literal, NoReturn, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.agent import AgentActor
from app.routers.agent import get_agent_actor, require_agent_scopes
from app.schemas.supplier_quota import (
    AgentQuotaCoverage,
    AgentQuotaRepair,
    SupplierAccountCreate,
    SupplierAccountMerge,
    SupplierAccountResponse,
    SupplierAccountUpdate,
    SupplierCapacity,
    SupplierCapacityRead,
    SupplierActorLink,
    SupplierAllocationSet,
    SupplierCorrectionCreate,
    SupplierCostLimits,
    SupplierLedgerPage,
    SupplierMeasurementResponse,
    SupplierModelSettingUpdate,
    SupplierObservationCreate,
    SupplierQuotaMeasurement,
    SupplierResolution,
    SupplierRunAttribution,
    SupplierRunPage,
    SupplierTrainingReceipt,
    SupplierWindowUpdate,
)
from app.services.supplier_capacity_service import SupplierCapacityService
from app.services.quota_coverage import QuotaCoverageService
from app.services.supplier_quota_service import (
    QUOTA_REPORT_SCOPES,
    SupplierQuotaError,
    SupplierQuotaService,
    quota_report_scope_refusal,
    read_access,
    require_admin,
)
from app.services.supplier_limit_service import SupplierLimitService
from app.services.supplier_run_service import SupplierRunService

router = APIRouter()
Database = Annotated[AsyncSession, Depends(get_db, scope="function")]


def _refuse(exc: Exception) -> NoReturn:
    if isinstance(exc, SupplierQuotaError):
        raise HTTPException(status_code=exc.status, detail=exc.detail())
    if isinstance(exc, LookupError):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail={"code": "supplier_account_not_found", "message": str(exc)})
    raise exc


def _refuse_quota_scope(_exc: Exception) -> NoReturn:
    """Refuse a measurement before its body is read with the service's own refusal and next step."""
    _refuse(quota_report_scope_refusal())


def _access(request: Request) -> str:
    return read_access(getattr(request.state, "authority", None))


def _admin(request: Request) -> None:
    require_admin(getattr(request.state, "authority", None))


Admin = Depends(_admin)


@router.post(
    "/agent/supplier-quota/measurements",
    response_model=SupplierMeasurementResponse,
    dependencies=[Depends(require_agent_scopes(*QUOTA_REPORT_SCOPES, on_refusal=_refuse_quota_scope))],
)
async def record_supplier_quota_measurement(
    data: SupplierQuotaMeasurement,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Database,
):
    """Record the weekly windows the agent's harness shows (percent used, reset time) and any session limit.

    The saved assignment of the authenticated agent selects the account.
    An unassigned agent gets a reason and guidance without changing any account.
    A session limit holds automatic work of this agent on that account and refuses no
    start by hand. One that was already over at observed_at counts as none. While a
    limit runs, a newer measurement without one clears it. After its end, a newer
    measurement without one clears it only when at least one of its windows counts.
    """
    try:
        return await SupplierQuotaService(db).record_measurement(actor, data)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts", response_model=list[SupplierAccountResponse])
async def list_supplier_accounts(request: Request, db: Database):
    """Every supplier account with its windows (used, remaining, reset time, source, age, stale) and actors."""
    return await SupplierQuotaService(db).list_accounts(access=_access(request))


@router.get("/supplier-accounts/resolve", response_model=SupplierResolution)
async def resolve_supplier_account(
    request: Request,
    db: Database,
    actor_id: Optional[int] = Query(default=None, gt=0),
    catalog_key: Optional[str] = Query(default=None, min_length=1, max_length=120),
):
    """The one account an actor or catalog model draws on, or why none (not set, ambiguous, local model)."""
    _access(request)
    try:
        return await SupplierQuotaService(db).resolve(actor_id=actor_id, catalog_key=catalog_key)
    except Exception as exc:
        _refuse(exc)


@router.post("/supplier-accounts", response_model=SupplierAccountResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Admin])
async def create_supplier_account(data: SupplierAccountCreate, db: Database):
    """Create an account; API accounts need the month limit a person sets and its currency."""
    try:
        return await SupplierQuotaService(db).create_account(data)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts/coverage", response_model=list[AgentQuotaCoverage])
async def quota_coverage(db: Database):
    """Review all actors, unresolved bindings and elapsed local work without changing assignments."""
    return await QuotaCoverageService(db).report()


@router.put("/supplier-accounts/coverage/{actor_id}", response_model=AgentQuotaCoverage, dependencies=[Admin])
async def repair_quota_coverage(actor_id: int, data: AgentQuotaRepair, db: Database):
    try:
        return await QuotaCoverageService(db).repair(actor_id, data)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts/{account_id}", response_model=SupplierAccountResponse)
async def get_supplier_account(account_id: int, request: Request, db: Database):
    try:
        return await SupplierQuotaService(db).get_account(account_id, access=_access(request))
    except Exception as exc:
        _refuse(exc)


@router.patch("/supplier-accounts/{account_id}", response_model=SupplierAccountResponse, dependencies=[Admin])
async def update_supplier_account(account_id: int, data: SupplierAccountUpdate, db: Database):
    """Rename an account, change its defaults or billing day, or disable it."""
    try:
        return await SupplierQuotaService(db).update_account(account_id, data)
    except Exception as exc:
        _refuse(exc)


@router.patch("/supplier-accounts/{account_id}/windows/{window_key}", response_model=SupplierAccountResponse,
              dependencies=[Admin])
async def update_supplier_window(account_id: int, window_key: str, data: SupplierWindowUpdate, db: Database):
    """Set an API month limit or a window's catalog keys; declares a subscription sub-limit window if missing."""
    try:
        return await SupplierQuotaService(db).update_window(account_id, window_key, data)
    except Exception as exc:
        _refuse(exc)


@router.post("/supplier-accounts/{account_id}/observations", response_model=SupplierAccountResponse,
             dependencies=[Admin])
async def record_supplier_observation(account_id: int, data: SupplierObservationCreate, db: Database):
    """Enter an observed used or remaining amount when no agent can measure it."""
    try:
        return await SupplierQuotaService(db).record_observation(account_id, data)
    except Exception as exc:
        _refuse(exc)


@router.post("/supplier-accounts/{account_id}/corrections", response_model=SupplierAccountResponse,
             dependencies=[Admin])
async def record_supplier_correction(account_id: int, data: SupplierCorrectionCreate, db: Database):
    """Correct the amount used, with a reason and optionally the run it concerns."""
    try:
        return await SupplierQuotaService(db).record_correction(account_id, data)
    except Exception as exc:
        _refuse(exc)


@router.put("/supplier-accounts/{account_id}/actors/{actor_id}", response_model=SupplierAccountResponse,
            dependencies=[Admin])
async def link_supplier_actor(account_id: int, actor_id: int, db: Database, data: Optional[SupplierActorLink] = None):
    try:
        return await SupplierQuotaService(db).link_actor(account_id, actor_id, data or SupplierActorLink())
    except Exception as exc:
        _refuse(exc)


@router.delete("/supplier-accounts/{account_id}/actors/{actor_id}", response_model=SupplierAccountResponse,
               dependencies=[Admin])
async def unlink_supplier_actor(account_id: int, actor_id: int, db: Database,
                                expected_revision: Optional[int] = Query(default=None, ge=1)):
    """Unlink an agent and return it to day-based planning."""
    try:
        return await SupplierQuotaService(db).unlink_actor(account_id, actor_id,
                                                           SupplierActorLink(expected_revision=expected_revision))
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts/{account_id}/allocations", response_model=SupplierCostLimits)
async def list_supplier_allocations(account_id: int, request: Request, db: Database):
    """An API account's month total, spent and reserved, and each agent's allocation; percentages for planning readers."""
    try:
        return await SupplierLimitService(db).list_allocations(account_id, access=_access(request))
    except Exception as exc:
        _refuse(exc)


@router.put("/supplier-accounts/{account_id}/allocations/{actor_id}", response_model=SupplierAccountResponse,
            dependencies=[Admin])
async def set_supplier_allocation(account_id: int, actor_id: int, data: SupplierAllocationSet, db: Database):
    """Set an API agent's share of the total. A person with admin authority only; raising it needs a reason.

    Refused with ``cost_allocation_exceeds_total`` (total, allocated, requested) when the shares would sum above
    the total. Every change is a ledger entry naming the person, the old and new amounts and the reason.
    """
    try:
        return await SupplierLimitService(db).set_allocation(account_id, actor_id, data)
    except Exception as exc:
        _refuse(exc)


@router.delete("/supplier-accounts/{account_id}/allocations/{actor_id}", response_model=SupplierAccountResponse,
               dependencies=[Admin])
async def remove_supplier_allocation(account_id: int, actor_id: int, db: Database,
                                     expected_revision: Optional[int] = Query(default=None, ge=1),
                                     reason: Optional[str] = Query(default=None, min_length=1, max_length=2000)):
    """Remove an agent's allocation: it gets no API work until it has one again."""
    try:
        return await SupplierLimitService(db).remove_allocation(
            account_id, actor_id, SupplierAllocationSet(amount=0, reason=reason, expected_revision=expected_revision))
    except Exception as exc:
        _refuse(exc)


@router.post("/supplier-accounts/{account_id}/merge",response_model=SupplierAccountResponse, dependencies=[Admin])
async def merge_supplier_accounts(account_id: int, data: SupplierAccountMerge, db: Database):
    """Move every agent of the source account to this account and disable the source."""
    try:
        return await SupplierQuotaService(db).merge_accounts(account_id, data)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts/{account_id}/ledger", response_model=SupplierLedgerPage)
async def list_supplier_ledger(
    account_id: int,
    request: Request,
    db: Database,
    before_id: Optional[int] = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=200),
):
    """Ledger entries, newest first; PM agents see entries without the principal."""
    try:
        return await SupplierQuotaService(db).ledger(account_id, access=_access(request), before_id=before_id,
                                                     limit=limit)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-accounts/{account_id}/runs", response_model=SupplierRunPage)
async def list_supplier_runs(
    account_id: int,
    request: Request,
    db: Database,
    before_id: Optional[int] = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=200),
    flag: Optional[Literal["none", "unmeasured", "unreported", "partial", "unconvertible"]] = Query(default=None),
):
    """What each run charged, newest first: estimate, measurements around it, booked total, basis and flag.

    Runs that ended over 30 minutes ago without a measurement (subscription) or
    a usable usage report (API) are flagged before the page is read.
    """
    try:
        return await SupplierRunService(db).list_runs(account_id, access=_access(request), before_id=before_id,
                                                      limit=limit, flag=flag)
    except Exception as exc:
        _refuse(exc)


@router.put("/supplier-accounts/{account_id}/runs/{run_id}/attribution",
            response_model=SupplierTrainingReceipt, dependencies=[Admin])
async def record_supplier_run_attribution(account_id: int, run_id: int, data: SupplierRunAttribution, db: Database):
    """Attach a trusted supervisor's session totals to a settled subscription run, once."""
    try:
        return await SupplierRunService(db).record_attribution(account_id, run_id, data)
    except Exception as exc:
        _refuse(exc)


@router.put("/supplier-accounts/{account_id}/models/{catalog_key}", response_model=SupplierCapacity,
            dependencies=[Admin])
async def set_supplier_model(account_id: int, catalog_key: str, data: SupplierModelSettingUpdate, db: Database):
    """Set or clear a model's person weight (units per planned hour) and target utilization on an account.

    A person weight wins over the measured weight until it is cleared with null;
    the measured weight stays visible as the suggestion.
    """
    try:
        return await SupplierCapacityService(db).set_model(account_id, catalog_key, data)
    except Exception as exc:
        _refuse(exc)


@router.get("/supplier-capacity", response_model=SupplierCapacityRead)
async def read_supplier_capacity(
    request: Request,
    db: Database,
    account_id: Optional[int] = Query(default=None, gt=0),
    catalog_key: Optional[str] = Query(default=None, min_length=1, max_length=120),
    actor_id: Optional[int] = Query(default=None, gt=0),
):
    """What each model, and each agent bound to it, can still take, with every input of the calculation.

    Available units are the smallest remainder of the windows that apply to the
    model (capped by the agent's allocation where one exists); available hours
    divide them by the model's weight. No account or measurement reads as
    ``unknown`` and no weight as ``learning``, never as zero.
    """
    access = read_access(getattr(request.state, "authority", None), worker_ok=True)
    try:
        return await SupplierCapacityService(db).read(account_id=account_id, catalog_key=catalog_key,
                                                      actor_id=actor_id, access=access,
                                                      viewer_id=getattr(request.state, "authority", None).actor_id
                                                      if access == "worker" else None)
    except Exception as exc:
        _refuse(exc)
