"""The typed not-found error is a lookup error for the MCP layer and keeps the status of the value error it replaces over REST."""

import hashlib

import httpx
import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified

from app import mcp_server
from app.authority import Authority
from app.main import app
from app.models.identity import WorkspaceAuthorityState
from app.models.iteration import Iteration
from app.models.recovery import ApplicationSnapshot
from app.routers import agent, agent_catalog, agent_planning
from app.routers.task_domain import domain_result
from app.services.snapshot_service import SnapshotService
from app.utils.not_found import NotFoundError, is_plain_lookup_error
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


def test_a_not_found_error_is_both_a_lookup_and_a_value_error():
    error = NotFoundError("Task not found or inaccessible")
    assert isinstance(error, LookupError) and isinstance(error, ValueError)
    assert error.code == "not_found" and str(error) == "Task not found or inaccessible"
    assert is_plain_lookup_error(LookupError("gone")) and not is_plain_lookup_error(error)


@pytest.mark.parametrize("handler", [agent._handle_agent_error, agent_planning._handle_agent_error,
                                     agent_catalog._handle_model_error])
def test_agent_routes_keep_the_status_a_value_error_had(handler):
    with pytest.raises(HTTPException) as plain:
        handler(LookupError("Iteration with id 9 not found"))
    assert plain.value.status_code == 404
    with pytest.raises(HTTPException) as typed:
        handler(NotFoundError("Iteration with id 9 not found"))
    with pytest.raises(HTTPException) as legacy:
        handler(ValueError("Iteration with id 9 not found"))
    assert typed.value.status_code == legacy.value.status_code == 400


async def test_the_task_domain_routes_keep_the_status_a_value_error_had():
    async def raising(error):
        raise error

    refused = {}
    for name, error in (("typed", NotFoundError("Task not found or inaccessible")),
                        ("legacy", ValueError("Task not found or inaccessible")),
                        ("lookup", LookupError("Task not found or inaccessible"))):
        with pytest.raises(HTTPException) as caught:
            await domain_result(raising(error))
        refused[name] = caught.value.status_code
    assert refused == {"typed": 422, "legacy": 422, "lookup": 404}


def test_the_mcp_layer_reports_the_type_and_ignores_the_message():
    missing = mcp_server._structured_tool_error(NotFoundError("Task not found or inaccessible"))
    assert '"agent_resource_not_found"' in missing
    invalid = mcp_server._structured_tool_error(ValueError("Task not found or inaccessible"))
    assert '"agent_validation_error"' in invalid
    assert mcp_server._reads_as_missing(NotFoundError("anything")) and not mcp_server._reads_as_missing(ValueError("not found"))


async def test_restoring_a_snapshot_that_names_a_missing_milestone_is_still_a_bad_request(managed_store):
    factory, scenario, _, _ = managed_store
    iteration_id = scenario.iterations[0]
    async with factory() as db:
        operator = await db.get(WorkspaceAuthorityState, 1)
        db.info["authority"] = Authority(operator.operator_principal_id, "system", workspace_role="operator")
        saved = await SnapshotService(db).create_snapshot(iteration_id, "tamper")
        await db.commit()
    async with factory() as db:
        row = await db.scalar(select(ApplicationSnapshot).where(ApplicationSnapshot.filename == saved))
        payload = dict(row.payload)
        tasks = [dict(task) for task in payload["tasks"]]
        tasks[0]["milestone_id"] = 987654
        payload["tasks"] = tasks
        row.payload = payload
        flag_modified(row, "payload")
        row.checksum = hashlib.sha256(SnapshotService._encode(payload)).hexdigest()
        await db.commit()
        revision = (await db.get(Iteration, iteration_id)).revision
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as operator:
        result = await operator.post(
            f"/api/iterations/{iteration_id}/snapshots/{saved}/restore",
            headers={"X-Admin-API-Key": "managed-operator-fixture"},
            json={"confirm": True, "expected_revision": revision})
    assert result.status_code == 400, result.text
    assert "987654" in result.text and "not found" in result.text
