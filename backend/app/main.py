import hmac
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import TimeoutError as SQLAlchemyTimeoutError

from app.config import get_settings
from app.database import close_database, init_db
from app.database_runtime import DatabaseConflictError, DatabaseUnavailableError
from app.maintenance import (
    MaintenanceModeError,
    RuntimeBoundaryMiddleware,
    maintenance_state,
)
from app.observability import collect_metrics, readiness_snapshot
from app.query_limits import CollectionLimitExceededError
from app.commands import AggregateVersionConflict, HierarchyScopeError, PlanningConflict
from app.authority import AuthorityError
from app.admin_read import AdminReadRedactionMiddleware
from app.project_access import ProjectAccessNoticeMiddleware
from app.http_authority import enforce_http_authority
from app.routers import identity, task_domain, capacity, delivery_dependencies, discussion, time_entries
from app.runtime_telemetry import metrics
from app.mutation_versions import MissingMutationRevision
from app.routers import agent, agent_catalog, agent_connect, agent_planning, agent_skill_bundles, calendars, iterations, team, tasks, projects, gantt, github, intake, llm, export, snapshots, plan_shares, session, scheduling_rules, email_settings, triage, templates, labels, saved_views, request_sources, outbound_webhooks, system_settings, maintenance_windows, supplier_accounts
from app.mcp_server import mcp, mount_mcp_http

settings = get_settings()


def redact_sign_in_access_log(record: logging.LogRecord) -> bool:
    # Uvicorn supplies the path and query in its third access-log argument.
    if isinstance(record.args, tuple) and len(record.args) == 5:
        client, method, request_target, version, response_status = record.args
        path, _, _ = request_target.partition("?")
        if path == f"{settings.api_prefix}/auth/callback":
            record.args = (client, method, path, version, response_status)
    return True


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    access_log = logging.getLogger("uvicorn.access")
    access_log.addFilter(redact_sign_in_access_log)
    try:
        async with mcp.session_manager.run():
            # Web startup is entirely assert-only. Dedicated migration/repair
            # commands own DDL and default creation; dedicated workers own
            # durable outbound delivery.
            if settings.database_process_role != "web":
                raise RuntimeError("app.main may run only with DATABASE_PROCESS_ROLE=web")
            await init_db()
            if not settings.workchord_admin_step_up_enabled:
                logging.getLogger(__name__).warning(
                    "WORKCHORD_ADMIN_STEP_UP_ENABLED is false: sensitive admin writes do not need a fresh re-authentication.")
            yield
    finally:
        access_log.removeFilter(redact_sign_in_access_log)
        await close_database()


app = FastAPI(
    title="WorkChord API",
    description="API для планирования работ команды разработки",
    version="1.14.2",
    lifespan=lifespan,
    dependencies=[Depends(enforce_http_authority)],
)


from app.services.planning_input_context import PlanningInputUnavailable
from app.services.session_service import untrusted_proxy_warnings


@app.exception_handler(PlanningInputUnavailable)
async def planning_input_unavailable_handler(request: Request, exc: PlanningInputUnavailable):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(PlanningConflict)
async def planning_conflict(request: Request, exc: PlanningConflict):
    return JSONResponse(status_code=409, content={"detail": exc.detail()})


@app.exception_handler(MissingMutationRevision)
async def missing_mutation_revision(request: Request, exc: MissingMutationRevision):
    return JSONResponse(status_code=422, content={"detail": exc.detail()}, headers={"Cache-Control": "no-store"})


@app.exception_handler(AggregateVersionConflict)
async def aggregate_version_conflict(request: Request, exc: AggregateVersionConflict):
    return JSONResponse(status_code=409, content={"detail": exc.detail()}, headers={"Cache-Control": "no-store"})


@app.exception_handler(AuthorityError)
async def authority_error(request: Request, exc: AuthorityError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.detail()}, headers={"Cache-Control": "no-store"})


@app.exception_handler(HierarchyScopeError)
async def hierarchy_scope_error(request: Request, exc: HierarchyScopeError):
    return JSONResponse(status_code=409, content={"detail": exc.detail()}, headers={"Cache-Control": "no-store"})


from app.services.accepted_prerequisites import PrerequisitesNotClosed


@app.exception_handler(PrerequisitesNotClosed)
async def prerequisites_not_closed(request: Request, exc: PrerequisitesNotClosed):
    # The request's command checks prerequisites once all its writes applied, after the route returned.
    return JSONResponse(status_code=409, content={"detail": exc.detail()}, headers={"Cache-Control": "no-store"})


app.include_router(identity.router, prefix=settings.api_prefix, tags=["Identity"])
app.include_router(task_domain.router, prefix=settings.api_prefix, tags=["Task domain"])
app.include_router(delivery_dependencies.router, prefix=settings.api_prefix, tags=["Delivery dependencies"])
app.include_router(discussion.router, prefix=settings.api_prefix, tags=["Discussion"])
app.include_router(time_entries.router, prefix=settings.api_prefix, tags=["Time entries"])


@app.exception_handler(RequestValidationError)
async def redact_request_validation_input(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return useful validation locations without echoing credentials or fences."""
    errors = []
    for error in exc.errors():
        item = {
            "type": error.get("type", "value_error"),
            "loc": list(error.get("loc", ())),
            "msg": error.get("msg", "Request validation failed"),
        }
        # A rule that carries a stable code (the team manifest rules) names it beside the English message.
        cause = (error.get("ctx") or {}).get("error")
        code = getattr(cause, "code", None)
        if isinstance(code, str):
            item["code"] = code
            item["params"] = {
                key: value
                for key, value in (getattr(cause, "params", None) or {}).items()
                if isinstance(value, (str, int, float, bool))
            }
        errors.append(item)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": errors},
    )


@app.exception_handler(MaintenanceModeError)
async def maintenance_mode_error(
    request: Request, exc: MaintenanceModeError
) -> JSONResponse:
    """Keep hidden-write fences typed even when raised by a dependency."""
    del request
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": exc.detail()},
        headers={
            "Retry-After": str(exc.detail()["retry_after_seconds"]),
            "Cache-Control": "no-store",
        },
    )


@app.exception_handler(CollectionLimitExceededError)
async def collection_limit_error(
    request: Request, exc: CollectionLimitExceededError
) -> JSONResponse:
    """Refuse oversized synchronous graphs without silent truncation."""
    del request
    return JSONResponse(
        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        content={"detail": exc.detail()},
        headers={"Cache-Control": "no-store"},
    )


@app.exception_handler(DatabaseConflictError)
async def database_conflict_error(
    request: Request, exc: DatabaseConflictError
) -> JSONResponse:
    """Expose exhausted replay-safe conflicts without leaking DB details."""
    del request
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "detail": {
                "code": "database_transaction_conflict",
                "message": str(exc),
            }
        },
        headers={"Cache-Control": "no-store"},
    )


@app.exception_handler(DatabaseUnavailableError)
async def database_unavailable_error(
    request: Request, exc: DatabaseUnavailableError
) -> JSONResponse:
    """Expose exhausted transient availability failures as retryable 503s."""
    del request
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": {
                "code": "database_unavailable",
                "message": str(exc),
            }
        },
        headers={"Cache-Control": "no-store", "Retry-After": "1"},
    )


@app.exception_handler(SQLAlchemyTimeoutError)
async def database_pool_timeout_error(
    request: Request, exc: SQLAlchemyTimeoutError
) -> JSONResponse:
    """Turn pool saturation into an observable retryable failure."""
    del request, exc
    metrics.increment("workchord_database_pool_timeouts_total")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": {
                "code": "database_pool_timeout",
                "message": "Database connection capacity is temporarily exhausted",
            }
        },
        headers={"Cache-Control": "no-store", "Retry-After": "1"},
    )


# Admin reads by an agent's admin:read scope leave only through the redaction layer.
app.add_middleware(AdminReadRedactionMiddleware)
# An agent without a project role is told why its reads are empty and its refusals say what to do.
app.add_middleware(ProjectAccessNoticeMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RuntimeBoundaryMiddleware)

# Routers
app.include_router(calendars.router, prefix=settings.api_prefix, tags=["Calendars"])
app.include_router(iterations.router, prefix=settings.api_prefix, tags=["Iterations"])
app.include_router(team.router, prefix=settings.api_prefix, tags=["Team"])
app.include_router(capacity.router, prefix=settings.api_prefix, tags=["Capacity"])
app.include_router(tasks.router, prefix=settings.api_prefix, tags=["Tasks"])
app.include_router(projects.router, prefix=settings.api_prefix, tags=["Projects"])
app.include_router(gantt.router, prefix=settings.api_prefix, tags=["Gantt"])
app.include_router(github.router, prefix=settings.api_prefix, tags=["GitHub"])
app.include_router(intake.router, prefix=settings.api_prefix, tags=["Intake"])
app.include_router(llm.router, prefix=settings.api_prefix, tags=["LLM"])
app.include_router(export.router, prefix=settings.api_prefix, tags=["Export"])
app.include_router(snapshots.router, prefix=settings.api_prefix, tags=["Snapshots"])
app.include_router(plan_shares.router, prefix=settings.api_prefix, tags=["Plan Shares"])
app.include_router(session.router, prefix=settings.api_prefix, tags=["Session"])
app.include_router(scheduling_rules.router, prefix=settings.api_prefix, tags=["Scheduling Rules"])
app.include_router(email_settings.router, prefix=settings.api_prefix, tags=["Email Settings"])
app.include_router(agent.router, prefix=settings.api_prefix, tags=["Agent"])
app.include_router(agent_catalog.router, prefix=settings.api_prefix, tags=["Agent Catalog"])
app.include_router(agent_planning.router, prefix=settings.api_prefix, tags=["Agent Planning"])
app.include_router(
    agent_skill_bundles.router,
    prefix=settings.api_prefix,
    tags=["Agent Skill Bundles"],
)
app.include_router(
    agent_skill_bundles.well_known_router,
    tags=["Agent Skill Bundles"],
)
app.include_router(agent_connect.router, tags=["Agent Connect"])
app.include_router(triage.router, prefix=settings.api_prefix, tags=["Triage"])
app.include_router(templates.router, prefix=settings.api_prefix, tags=["Templates"])
app.include_router(labels.router, prefix=settings.api_prefix, tags=["Labels"])
app.include_router(saved_views.router, prefix=settings.api_prefix, tags=["Saved Views"])
app.include_router(request_sources.router, prefix=settings.api_prefix, tags=["Request Sources"])
app.include_router(outbound_webhooks.router, prefix=settings.api_prefix, tags=["Outbound Webhooks"])
app.include_router(system_settings.router, prefix=settings.api_prefix, tags=["System Settings"])
app.include_router(maintenance_windows.router, prefix=settings.api_prefix, tags=["Maintenance Windows"])
app.include_router(supplier_accounts.router, prefix=settings.api_prefix, tags=["Supplier Accounts"])
mount_mcp_http(app, f"{settings.api_prefix}/mcp")


@app.get("/health")
async def health_check():
    """Backward-compatible process liveness endpoint."""
    return {"status": "ok", "maintenance": maintenance_state()}


@app.get("/health/live")
async def liveness_check():
    """Report only whether this process can service HTTP."""
    return {"status": "ok", "maintenance": maintenance_state()}


def _readiness_detail_authorized(request: Request, expected: str) -> bool:
    """Compare the optional readiness-detail token in constant time."""
    if not expected:
        return False
    presented = request.headers.get("x-readiness-detail-token", "")
    return hmac.compare_digest(
        presented.encode("utf-8"), expected.encode("utf-8")
    )


@app.get("/health/ready")
async def readiness_check(request: Request):
    """Fail when the database is unavailable or not at packaged Alembic head."""
    ready, payload = await readiness_snapshot()
    settings = get_settings()
    if settings.workchord_auth_mode == "managed" and not _readiness_detail_authorized(
        request, settings.readiness_detail_token
    ):
        payload = {"status": "ready" if ready else "not_ready"}
    else:
        warnings = untrusted_proxy_warnings()
        if warnings:
            payload = {**payload, "warnings": warnings}
    return JSONResponse(status_code=200 if ready else 503, content=payload)


@app.get("/.well-known/workchord-build.json")
async def build_identity():
    """Expose non-secret immutable build identity for internal attestation."""
    from app.autonomy.contracts.postgresql import load_postgresql_contract_bundle
    from app.build_identity import load_backend_build_identity

    return {
        **load_backend_build_identity().model_dump(mode="json"),
        "contract_manifest_digest": (
            load_postgresql_contract_bundle().manifest_digest
        ),
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics_endpoint():
    """Export process/database qualification inputs without SQL or secrets."""
    await collect_metrics()
    return PlainTextResponse(
        metrics.render_prometheus(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )
