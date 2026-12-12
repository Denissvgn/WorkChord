"""Compatibility coverage for persisted and projected run-model trust evidence."""

from __future__ import annotations

from datetime import UTC, datetime
import json

import pytest

from app.models.agent import AgentRun
from app.routers.agent import _run_detail_response, _run_response
from app.schemas.agent import AgentRunCreate
from app.services.agent_service import AgentService


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("reported_model", "expected_trust_state"),
    [
        (None, "unreported"),
        ("   ", "unreported"),
        ("legacy-runtime-alias", "unverifiable"),
    ],
)
async def test_legacy_run_start_classifies_reported_model_evidence(
    db_session, actor_factory,
    reported_model: str | None,
    expected_trust_state: str,
) -> None:
    # Exercise the quota lookup and persisted evidence in the same transaction as a legacy start.
    actor = await actor_factory(name="legacy-runner", scopes=json.dumps(["runs:write"]))
    run = await AgentService(db_session).start_run(actor, AgentRunCreate(model=reported_model))
    run_id = run.id
    db_session.expunge(run)
    run = await db_session.get(AgentRun, run_id)
    assert run is not None and run.actor_id == actor.id
    assert run.model_trust_state == expected_trust_state
    assert run.model_match_basis is None


@pytest.mark.contract
def test_rest_run_projections_preserve_binding_and_model_trust_evidence() -> None:
    timestamp = datetime(2026, 7, 27, 12, tzinfo=UTC)
    run = AgentRun(
        id=17,
        task_id=23,
        actor_id=29,
        assignment_id=31,
        claim_generation=3,
        status="succeeded",
        trace_id="trace-model-trust",
        model_binding_id=37,
        model_binding_revision=5,
        configured_model_alias="runtime-model-alias",
        resolved_model_id="catalog-model-key",
        model_trust_state="matched",
        model_match_basis="catalog_key",
        model="catalog-model-key",
        run_metadata="{}",
        artifact_links="[]",
        started_at=timestamp,
        ended_at=timestamp,
        heartbeat_at=timestamp,
    )
    service = AgentService(None)  # type: ignore[arg-type]

    response = _run_response(service, run)
    detail = _run_detail_response(service, run)

    for projection in (response, detail):
        assert projection.model_binding_id == 37
        assert projection.model_binding_revision == 5
        assert projection.configured_model_alias == "runtime-model-alias"
        assert projection.resolved_model_id == "catalog-model-key"
        assert projection.model_trust_state == "matched"
        assert projection.model_match_basis == "catalog_key"
