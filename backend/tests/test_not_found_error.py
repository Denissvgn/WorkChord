"""The typed not-found error is a lookup error for the MCP layer and keeps the status of the value error it replaces over REST."""

import pytest
from fastapi import HTTPException

from app import mcp_server
from app.routers import agent, agent_catalog, agent_planning
from app.routers.task_domain import domain_result
from app.utils.not_found import NotFoundError, is_plain_lookup_error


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
