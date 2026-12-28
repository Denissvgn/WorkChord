"""The public feature list names only features this server has."""

import asyncio

from app.main import app
from app.mcp_server import mcp
from app.routers.identity import NativeConnectionStart
from app.schemas.external_link import ExternalLinkProvider
from app.schemas.release import ReleaseResponse
from app.server_features import SERVER_FEATURES
from tests.test_delivery_scenarios import delivery_store
from tests.test_managed_authority import client, managed_store
from tests.test_observer_sessions import local_store


def routes():
    return {(method.upper(), path) for path, operations in app.openapi()["paths"].items() for method in operations}


EVIDENCE = {
    "reviewer-feasibility-v1": lambda: ("GET", "/api/agent/tasks/{task_id}/reviewer-feasibility") in routes()
    and "agent_get_reviewer_feasibility" in {tool.name for tool in asyncio.run(mcp.list_tools())},
    "operating-teams-v1": lambda: {
        ("GET", "/api/actor-directory"), ("GET", "/api/operating-teams"),
        ("POST", "/api/operating-teams"), ("PATCH", "/api/operating-teams/{team_id}"),
        ("GET", "/api/operating-teams/transition"), ("POST", "/api/operating-teams/transition"),
    } <= routes() and {"agent_list_directory_actors", "agent_get_project_team"}
    <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "agent-quota-coverage-v1": lambda: {
        ("GET", "/api/supplier-accounts/coverage"), ("PUT", "/api/supplier-accounts/coverage/{actor_id}"),
    } <= routes(),
    "task-model-choice-v1": lambda: {
        ("GET", "/api/tasks/{task_id}/model-choice"), ("POST", "/api/tasks/{task_id}/model-choice"),
    } <= routes() and {"agent_get_task_model_options", "agent_set_task_model"}
    <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "observer-sessions-v1": lambda: "access" in NativeConnectionStart.model_fields,
    "person-assignment-reads-v1": lambda: ("GET", "/api/agent/assignments") in routes(),
    "team-topology-read-v1": lambda: ("GET", "/api/agent/team-setup/topology") in routes(),
    "agdash-external-links-v1": lambda: ExternalLinkProvider("agdash") is ExternalLinkProvider.AGDASH,
    "harness-session-metadata-v1": lambda: __import__("app.models.agent", fromlist=["AgentRun"]).AgentRun.harness_session_id,
    "runtime-observations-v1": lambda: {("GET", "/api/agent/observations"), ("POST", "/api/agent/observations")} <= routes(),
    "person-run-reads-v1": lambda: ("GET", "/api/agent/runs") in routes(),
    "delivery-prerequisite-retarget-v1": lambda: ("PATCH", "/api/tasks/{task_id}/delivery-dependencies/{edge_id}") in routes(),
    "postponement-agent-tools-v1": lambda: {"agent_get_task_postponement", "agent_postpone_task", "agent_reactivate_task"}
    <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "release-deployments-v1": lambda: {
        ("GET", "/api/projects/{project_id}/releases/{release_id}/deployments"),
        ("POST", "/api/projects/{project_id}/releases/{release_id}/deployments"),
    } <= routes() and "deployments" in ReleaseResponse.model_fields
    and {"workspace_record_release_deployment", "workspace_list_release_deployments"}
    <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "delivery-time-v1": lambda: {
        ("GET", "/api/tasks/{task_id}/delivery-time"), ("GET", "/api/iterations/{iteration_id}/delivery-time"),
        ("POST", "/api/tasks/{task_id}/delivery-stages"),
    } <= routes() and {"agent_get_delivery_time", "agent_record_delivery_stages"}
    <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "retained-work-estimates-v1": lambda: ("POST", "/api/agent/recovery/{task_id}/estimate") in routes()
    and "agent_estimate_retained_work" in {tool.name for tool in asyncio.run(mcp.list_tools())},
    "agent-work-release-v1": lambda: {("POST", "/api/agent/recovery/{task_id}/release"),
                                      ("POST", "/api/agent/actors/{actor_id}/drain")} <= routes()
    and {"agent_release_recovery", "agent_drain_actor"} <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "verification-harness-sessions-v1": lambda: ("POST", "/api/agent/me/reviews/{assignment_id}/harness-sessions") in routes()
    and "agent_declare_review_harness_session" in {tool.name for tool in asyncio.run(mcp.list_tools())}
    and {"harness", "harness_sessions"} <= __import__("app.schemas.agent", fromlist=["AgentAssignmentReadItem"])
    .AgentAssignmentReadItem.model_fields.keys(),
    "run-harness-sessions-v1": lambda: ("POST", "/api/agent/me/runs/{run_id}/harness-sessions") in routes()
    and "agent_declare_run_harness_session" in {tool.name for tool in asyncio.run(mcp.list_tools())}
    and {"harness", "harness_sessions"} <= __import__("app.schemas.agent_run_read", fromlist=["AgentRunReadItem"])
    .AgentRunReadItem.model_fields.keys(),
    "merge-approval-receipt-v1": lambda: {("GET", "/api/agent/me/reviews/{assignment_id}/merge-approval"),
                                          ("POST", "/api/agent/me/reviews/merge-close")} <= routes()
    and {"agent_get_merge_approval", "agent_close_review_after_merge"} <= {tool.name for tool in asyncio.run(mcp.list_tools())},
    "recorded-owner-approvals-v1": lambda: {("GET", "/api/tasks/{task_id}/approvals"), ("POST", "/api/tasks/{task_id}/approvals")} <= routes()
    and {"agent_get_task_approvals", "agent_record_owner_approval"} <= {tool.name for tool in asyncio.run(mcp.list_tools())}
    and "owner_approval_gate" in __import__("app.schemas.task_brief", fromlist=["TaskBrief"]).TaskBrief.model_fields,
}


def test_every_listed_feature_is_present_and_named_once():
    assert len(SERVER_FEATURES) == len(set(SERVER_FEATURES))
    assert set(SERVER_FEATURES) == set(EVIDENCE)
    for name in SERVER_FEATURES:
        assert EVIDENCE[name](), name


async def anonymous_features():
    async with client() as anonymous:
        response = await anonymous.get("/api/auth/me")
    assert response.status_code == 200, response.text
    return response.json()["features"]


async def test_a_managed_server_lists_features_without_a_credential(managed_store):
    assert await anonymous_features() == list(SERVER_FEATURES)


async def test_a_trusted_local_server_lists_features_without_a_credential(local_store):
    assert await anonymous_features() == list(SERVER_FEATURES)
