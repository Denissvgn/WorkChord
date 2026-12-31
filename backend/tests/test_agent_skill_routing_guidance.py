"""Contract coverage for MAR-SKILL-001, MAR-SKILL-002, and MAR-PKG-001."""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile

import pytest

from app import mcp_agent_tools
from app.agent_contract import (
    MODEL_AWARE_ROUTING_FEATURE,
    agent_contract_features,
)
from app.main import app as main_app
from app.mcp_server import mcp
from app.routers import agent as agent_router
from app.schemas.agent import (
    AgentActorDrain,
    AgentHarnessSession,
    AgentMergeClose,
    AgentRecoveryRelease,
    AgentRetainedEstimate,
    AgentWorkSubmit,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    ModelAwareAgentWorkBegin,
)
from app.server_features import SERVER_FEATURES
from app.services import delivery_merge_gate
from app.services.scheduler_service import MemberSchedule
from app.schemas.agent_routing import (
    AgentRoutingPreviewCreate,
    TaskRoutingAssessmentCommand,
)
from scripts import build_agent_skills
from app.schemas.execution_usage import ExecutionUsageWrite
from app.schemas.task_model_choice import SetTaskModel


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPOSITORY_ROOT / "agent-skills"
MODEL_AWARE_BODY_MODELS = {
    model.__name__: model
    for model in (
        SetTaskModel,
        TaskRoutingAssessmentCommand,
        AgentRoutingPreviewCreate,
        ModelAwareAgentTaskAssignmentCreate,
        ModelAwareAgentTaskAssignmentUpdate,
        ModelAwareAgentWorkBegin,
    )
}


def _read(relative: str) -> str:
    return (REPOSITORY_ROOT / relative).read_text(encoding="utf-8")


def _normalized(relative: str) -> str:
    return re.sub(r"\s+", " ", _read(relative))


def _operation(operation_id: str) -> dict:
    matches = [
        operation
        for operation in build_agent_skills.ASSIGNED_WORK_V1_CONTRACT["operations"]
        if operation["id"] == operation_id
    ]
    assert len(matches) == 1
    return matches[0]


def _derived_band(axes: tuple[int, int, int, int, int]) -> str:
    if all(value == 1 for value in axes):
        return "routine"
    if any(value == 3 for value in axes):
        return "advanced"
    return "standard"


def _schema_refs(value: object) -> set[str]:
    if isinstance(value, dict):
        refs: set[str] = set()
        reference = value.get("$ref")
        if isinstance(reference, str):
            refs.add(reference.removeprefix("#/components/schemas/"))
        for item in value.values():
            refs.update(_schema_refs(item))
        return refs
    if isinstance(value, list):
        refs = set()
        for item in value:
            refs.update(_schema_refs(item))
        return refs
    return set()


@pytest.mark.contract
@pytest.mark.parametrize(
    ("label", "axes", "expected"),
    [
        ("Known one-file text correction", (1, 1, 1, 1, 1), "routine"),
        ("Normal multi-module feature", (2, 2, 2, 2, 2), "standard"),
        ("Novel cross-repository migration", (3, 2, 3, 3, 3), "advanced"),
        ("Small authentication permission change", (1, 1, 1, 3, 3), "advanced"),
        ("Large repetitive rename", (1, 1, 1, 1, 1), "routine"),
    ],
)
def test_pm_skill_covers_governed_difficulty_scenarios(
    label: str,
    axes: tuple[int, int, int, int, int],
    expected: str,
) -> None:
    guidance = _normalized(
        "agent-skills/workchord-pm/references/"
        "intake-planning-and-task-briefs.md"
    )

    assert _derived_band(axes) == expected
    assert label in guidance
    assert f"`{expected}`" in guidance
    assert "Difficulty is not priority, effort, elapsed time, or business value" in guidance
    assert "supervised compatibility routing" in guidance
    assert "A second assessment for the same task/policy version is a conflict" in guidance
    assert "bounded immutable history" in guidance


@pytest.mark.contract
def test_pm_skill_hard_gates_selection_before_cost() -> None:
    guidance = _normalized(
        "agent-skills/workchord-pm/references/"
        "assignment-scheduling-and-delivery-control.md"
    )

    assert "top team-member/capacity recommendation is never an exact actor" in guidance
    assert "Rank only eligible candidates" in guidance
    assert "Cost or latency never compensates" in guidance
    assert "If no candidate is eligible, create no assignment" in guidance
    assert "generate a fresh preview" in guidance
    assert "planned verifier" in guidance
    assert "not a capacity reservation" in guidance
    assert "In `shadow`, perform steps 1 through 6 only" in guidance
    assert "Perform model-bound assignment steps 7 and 8 only in effective `enforced` mode" in guidance


@pytest.mark.contract
def test_pm_skill_distinguishes_model_and_external_blockers() -> None:
    guidance = _normalized(
        "agent-skills/workchord-pm/references/"
        "verification-rework-and-recovery.md"
    )

    for trust_state in ("matched", "mismatch", "unreported", "unverifiable"):
        assert f"`{trust_state}`" in guidance
    assert "not attested" in guidance
    assert "Access denial" in guidance
    assert "non-model blockers" in guidance
    assert "Never downgrade an independent/specialist review requirement" in guidance
    assert "Resolution advances the task version" in guidance
    assert "one current assessment required by the reopened task version" in guidance


@pytest.mark.contract
def test_worker_skill_obeys_selected_binding_without_expanding_authority() -> None:
    skill = _normalized("agent-skills/workchord-worker/SKILL.md")
    lifecycle = _normalized(
        "agent-skills/workchord-worker/references/claim-run-and-task-state.md"
    )

    assert "send the exact assigned binding ID/revision" in skill
    assert "Never substitute another binding" in skill
    assert "do not request or perform a model-tier change yourself" in skill
    assert "reports effective `enforced` mode" in skill
    assert "In `off` or `shadow`, do not attempt model-aware begin" in skill
    assert "workers cannot change model bindings" in lifecycle
    assert "Do not substitute a default, cheaper, newer, or locally preferred model" in lifecycle
    assert "execution evidence, not a model request and not attestation" in lifecycle
    assert "Keep `trace_id` as your external run ID" in lifecycle
    assert "Never guess, derive, or invent a session identifier" in lifecycle


@pytest.mark.contract
def test_reviewer_role_has_its_own_package_within_the_verifier_preset() -> None:
    from app.schemas.agent_team_setup import (
        ROLE_PACKAGE_COMPATIBILITY,
        ROLE_SCOPE_PRESETS,
    )

    metadata = build_agent_skills.ROLE_METADATA["workchord-reviewer"]
    assert metadata["role"] == "verifier"
    assert ROLE_PACKAGE_COMPATIBILITY["verifier"] == ("workchord-reviewer",)
    preset = set(ROLE_SCOPE_PRESETS["verifier-v1"])
    assert set(metadata["required_scopes"]) | set(metadata["optional_scopes"]) <= preset
    for operation_id in ("review-queue", "review-verdict", "complete-context"):
        assert "verifier" in _operation(operation_id)["audience"]

    skill = _normalized("agent-skills/workchord-reviewer/SKILL.md")
    packet = _normalized(
        "agent-skills/workchord-reviewer/references/review-packet-and-verdict.md"
    )
    assert "Never accept part of a task" in skill
    assert "Stop and ask the PM when that worker is unknown or disabled" in skill
    assert "`independent_review_required`" in packet
    assert "Evidence from an older revision cannot support Accept" in packet
    pm_skill = _normalized("agent-skills/workchord-pm/SKILL.md")
    assert "you never accept work yourself" in pm_skill


@pytest.mark.contract
def test_model_aware_operation_contract_is_feature_gated() -> None:
    operation_ids = {
        "model-catalog",
        "routing-assessment-current",
        "routing-assessment-history",
        "routing-assessment-create",
        "routing-preview",
        "model-aware-assignment-create",
        "model-aware-assignment-update",
        "model-aware-begin",
    }
    operations = [_operation(operation_id) for operation_id in operation_ids]

    assert all(
        operation["required_feature"] == MODEL_AWARE_ROUTING_FEATURE
        for operation in operations
    )
    assert _operation("routing-preview")["rest"]["method"] == "POST"
    assert _operation("routing-preview")["summary"].endswith(
        "shadow may append bounded audit evidence."
    )
    history = _operation("routing-assessment-history")
    assert history["rest"]["query_parameters"] == [
        {"name": "limit", "required": False}
    ]
    assert history["mcp"]["tool"] == "agent_list_task_routing_assessments"
    assert _operation("model-catalog")["rest"]["query_parameters"] == [
        {"name": "include_disabled", "required": False}
    ]
    assert _operation("actor-roster")["rest"]["query_parameters"] == [
        {"name": "include_disabled", "required": False}
    ]

    assignment_fields = {
        field["name"]: field["required"]
        for field in _operation("model-aware-assignment-create")["rest"]["body"][
            "fields"
        ]
    }
    for field in (
        "assessment_id",
        "model_binding_id",
        "model_binding_revision",
        "routing_preview_id",
        "routing_preview_digest",
    ):
        assert assignment_fields[field]
    assert "routing_snapshot" not in assignment_fields

    begin_fields = {
        field["name"]: field["required"]
        for field in _operation("model-aware-begin")["rest"]["body"]["fields"]
    }
    assert begin_fields["model_binding_id"]
    assert begin_fields["model_binding_revision"]
    assert begin_fields["resolved_model_id"]


@pytest.mark.contract
@pytest.mark.asyncio
async def test_model_aware_package_contract_matches_live_rest_and_mcp() -> None:
    openapi_paths = main_app.openapi()["paths"]
    live_tools = {tool.name: tool for tool in await mcp.list_tools()}
    operations = [
        operation
        for operation in build_agent_skills.ASSIGNED_WORK_V1_CONTRACT["operations"]
        if operation["id"] in {"actor-roster", "actor-directory", "pipeline", "task-model-options", "task-model-save"}
        or operation.get("required_feature") == MODEL_AWARE_ROUTING_FEATURE
    ]

    for operation in operations:
        rest = operation["rest"]
        live_rest = openapi_paths[rest["path"]][rest["method"].lower()]
        live_parameters = {
            (parameter["in"], parameter["name"]): parameter
            for parameter in live_rest.get("parameters", [])
        }
        for location, key in (
            ("path", "path_parameters"),
            ("query", "query_parameters"),
            ("header", "header_parameters"),
        ):
            for parameter in rest[key]:
                live_parameter = live_parameters[(location, parameter["name"])]
                assert live_parameter["required"] is parameter["required"]

        body = rest["body"]
        if body is not None:
            body_model = MODEL_AWARE_BODY_MODELS[body["model"]]
            declared_fields = {
                field["name"]: field["required"] for field in body["fields"]
            }
            assert declared_fields == {
                name: field.is_required()
                for name, field in body_model.model_fields.items()
            }
            live_body_schema = live_rest["requestBody"]["content"][
                "application/json"
            ]["schema"]
            assert body["model"] in _schema_refs(live_body_schema)

        mcp_contract = operation["mcp"]
        live_tool_schema = live_tools[mcp_contract["tool"]].inputSchema
        declared_tool_parameters = {
            parameter["name"]: parameter["required"]
            for parameter in mcp_contract["parameters"]
        }
        assert set(live_tool_schema["properties"]) == set(declared_tool_parameters)
        live_required = set(live_tool_schema.get("required", []))
        assert declared_tool_parameters == {
            name: name in live_required for name in declared_tool_parameters
        }


@pytest.mark.contract
def test_server_advertises_complete_model_aware_feature() -> None:
    features = agent_contract_features(
        include_skill_bundles=True,
        model_aware_routing_mode="enforced",
    )

    assert agent_router.agent_contract_features is agent_contract_features
    assert mcp_agent_tools.agent_contract_features is agent_contract_features
    assert build_agent_skills.MODEL_AWARE_ROUTING_FEATURE == MODEL_AWARE_ROUTING_FEATURE
    assert MODEL_AWARE_ROUTING_FEATURE in features
    assert MODEL_AWARE_ROUTING_FEATURE not in agent_contract_features(
        include_skill_bundles=True,
        model_aware_routing_mode="off",
    )
    assert "skill-bundles-v1" in features
    assert len(features) == len(set(features))


@pytest.mark.contract
def test_distributed_review_guides_identify_the_verdict_and_its_receipt(tmp_path):
    build_agent_skills.build_release(SKILLS_ROOT, tmp_path)
    references = {
        "workchord-reviewer": "references/api-and-mcp.md",
        "workchord-pm": "references/verification-rework-and-recovery.md",
    }
    for role, guide in references.items():
        version = build_agent_skills.ROLE_METADATA[role]["version"]
        with ZipFile(tmp_path / f"{role}-{version}.zip") as archive:
            contents = archive.read(f"{role}/{guide}")
        assert contents == (SKILLS_ROOT / role / guide).read_bytes()
        for runtime in ("codex", "claude-code", "antigravity"):
            shipped = REPOSITORY_ROOT / "adapters" / runtime / "workchord-agent-roles" / "skills" / role / guide
            assert shipped.read_bytes() == contents
        text = contents.decode()
        for field in ("agent_submit_review_verdict", "POST /api/agent/me/reviews/verdict", "pass", "reject",
                      "expected_task_version", "reviewed_task_version", "review_assignment.id", "state=fulfilled",
                      "agent.verification_verdict", "evidence", "GET /api/tasks/{task_id}/reviews/current",
                      "kind=review", "verdict=accept"):
            assert field in text, (role, field)
        if role == "workchord-pm":
            for field in ("workspace_create_task_github_link", "merge_commit_sha", "acceptance_unknown_tasks"):
                assert field in text


@pytest.mark.contract
def test_role_versions_are_new_frozen_identities() -> None:
    baseline = json.loads(
        (SKILLS_ROOT / build_agent_skills.RELEASE_BASELINE_FILENAME).read_text(
            encoding="utf-8"
        )
    )
    releases = {
        (release["name"], release["version"]) for release in baseline["releases"]
    }
    catalogs = {catalog["version"] for catalog in baseline["catalogs"]}

    assert build_agent_skills.CATALOG_VERSION == "1.26.13"
    assert build_agent_skills.ROLE_METADATA["workchord-pm"]["version"] == "1.24.13"
    assert build_agent_skills.ROLE_METADATA["workchord-worker"]["version"] == "1.23.11"
    assert build_agent_skills.ROLE_METADATA["workchord-reviewer"]["version"] == "1.11.11"
    assert ("workchord-pm", "1.3.0") in releases
    assert ("workchord-worker", "1.2.0") in releases
    assert "1.3.0" in catalogs
    assert ("workchord-pm", "1.4.0") in releases
    assert ("workchord-worker", "1.3.0") in releases
    assert "1.4.0" in catalogs
    assert ("workchord-pm", "1.5.0") in releases
    assert ("workchord-worker", "1.4.0") in releases
    assert "1.5.0" in catalogs
    assert ("workchord-pm", "1.6.0") in releases
    assert ("workchord-worker", "1.5.0") in releases
    assert "1.6.0" in catalogs
    assert ("workchord-pm", "1.7.0") in releases
    assert ("workchord-worker", "1.6.0") in releases
    assert "1.7.0" in catalogs
    assert ("workchord-pm", "1.8.0") in releases
    assert ("workchord-worker", "1.7.0") in releases
    assert "1.8.0" in catalogs
    assert ("workchord-pm", "1.10.0") in releases
    assert ("workchord-worker", "1.9.0") in releases
    assert "1.10.0" in catalogs
    assert ("workchord-pm", "1.10.1") in releases
    assert ("workchord-worker", "1.9.1") in releases
    assert "1.10.1" in catalogs
    assert ("workchord-pm", "1.11.0") in releases
    assert ("workchord-worker", "1.10.0") in releases
    assert "1.11.0" in catalogs
    assert ("workchord-reviewer", "1.0.0") in releases
    assert ("workchord-pm", "1.11.1") in releases
    assert "1.11.1" in catalogs
    assert ("workchord-pm", "1.11.2") in releases
    assert "1.11.2" in catalogs
    assert ("workchord-pm", "1.12.0") in releases
    assert ("workchord-worker", "1.11.0") in releases
    assert ("workchord-reviewer", "1.1.0") in releases
    assert "1.12.0" in catalogs
    assert ("workchord-pm", "1.13.0") in releases
    assert ("workchord-worker", "1.12.0") in releases
    assert "1.13.0" in catalogs
    assert ("workchord-pm", "1.14.0") in releases
    assert ("workchord-worker", "1.13.0") in releases
    assert ("workchord-reviewer", "1.2.0") in releases
    assert "1.14.0" in catalogs
    assert ("workchord-worker", "1.14.0") in releases
    assert "1.15.0" in catalogs
    assert ("workchord-pm", "1.15.0") in releases
    assert ("workchord-worker", "1.15.0") in releases
    assert ("workchord-reviewer", "1.3.0") in releases
    assert "1.16.0" in catalogs
    assert ("workchord-pm", "1.15.1") in releases
    assert ("workchord-worker", "1.15.1") in releases
    assert ("workchord-reviewer", "1.3.1") in releases
    assert "1.17.0" in catalogs
    assert ("workchord-pm", "1.15.2") in releases
    assert ("workchord-reviewer", "1.3.2") in releases
    assert "1.17.1" in catalogs
    assert ("workchord-pm", "1.16.0") in releases
    assert ("workchord-worker", "1.16.0") in releases
    assert ("workchord-reviewer", "1.4.0") in releases
    assert "1.18.0" in catalogs
    assert ("workchord-pm", "1.17.0") in releases
    assert ("workchord-worker", "1.17.0") in releases
    assert ("workchord-reviewer", "1.5.0") in releases
    assert "1.19.0" in catalogs
    assert ("workchord-pm", "1.18.0") in releases
    assert ("workchord-worker", "1.18.0") in releases
    assert ("workchord-reviewer", "1.6.0") in releases
    assert "1.20.0" in catalogs
    assert ("workchord-pm", "1.19.0") in releases
    assert ("workchord-worker", "1.19.0") in releases
    assert ("workchord-reviewer", "1.7.0") in releases
    assert "1.21.0" in catalogs
    assert ("workchord-pm", "1.20.0") in releases
    assert "1.22.0" in catalogs
    assert ("workchord-pm", "1.21.2") in releases
    assert ("workchord-worker", "1.20.1") in releases
    assert ("workchord-reviewer", "1.8.2") in releases
    assert "1.23.2" in catalogs
    assert ("workchord-pm", "1.21.3") in releases
    assert ("workchord-worker", "1.20.2") in releases
    assert ("workchord-reviewer", "1.8.3") in releases
    assert "1.23.3" in catalogs
    assert ("workchord-pm", "1.21.5") in releases
    assert ("workchord-worker", "1.20.3") in releases
    assert ("workchord-reviewer", "1.8.5") in releases
    assert "1.23.5" in catalogs
    assert ("workchord-pm", "1.21.6") in releases
    assert "1.23.7" in catalogs
    assert ("workchord-pm", "1.21.7") in releases
    assert ("workchord-worker", "1.20.4") in releases
    assert ("workchord-reviewer", "1.8.6") in releases
    assert "1.23.7" in catalogs
    assert ("workchord-pm", "1.21.8") in releases
    assert ("workchord-worker", "1.20.5") in releases
    assert ("workchord-reviewer", "1.8.7") in releases
    assert "1.23.8" in catalogs
    assert ("workchord-pm", "1.21.9") in releases
    assert "1.23.9" in catalogs
    assert ("workchord-pm", "1.21.10") in releases
    assert "1.23.10" in catalogs
    assert ("workchord-pm", "1.21.11") in releases
    assert ("workchord-reviewer", "1.8.8") in releases
    assert "1.23.11" in catalogs
    assert ("workchord-pm", "1.22.0") in releases
    assert ("workchord-worker", "1.21.0") in releases
    assert ("workchord-reviewer", "1.9.0") in releases
    assert "1.24.0" in catalogs
    assert ("workchord-pm", "1.23.0") in releases
    assert ("workchord-worker", "1.22.0") in releases
    assert ("workchord-reviewer", "1.10.0") in releases
    assert "1.25.0" in catalogs
    assert ("workchord-pm", "1.24.0") in releases
    assert ("workchord-worker", "1.23.0") in releases
    assert ("workchord-reviewer", "1.11.0") in releases
    assert "1.26.0" in catalogs
    assert ("workchord-pm", "1.24.1") in releases
    assert ("workchord-worker", "1.23.1") in releases
    assert ("workchord-reviewer", "1.11.1") in releases
    assert "1.26.1" in catalogs
    assert ("workchord-pm", "1.24.2") in releases
    assert ("workchord-worker", "1.23.2") in releases
    assert ("workchord-reviewer", "1.11.2") in releases
    assert "1.26.2" in catalogs
    assert ("workchord-pm", "1.24.3") in releases
    assert "1.26.3" in catalogs
    assert ("workchord-pm", "1.24.4") in releases
    assert ("workchord-worker", "1.23.3") in releases
    assert ("workchord-reviewer", "1.11.3") in releases
    assert "1.26.4" in catalogs
    assert ("workchord-pm", "1.24.5") in releases
    assert ("workchord-worker", "1.23.4") in releases
    assert ("workchord-reviewer", "1.11.4") in releases
    assert "1.26.5" in catalogs
    assert ("workchord-pm", "1.24.6") in releases
    assert ("workchord-worker", "1.23.5") in releases
    assert ("workchord-reviewer", "1.11.5") in releases
    assert "1.26.6" in catalogs
    assert ("workchord-pm", "1.24.7") in releases
    assert "1.26.7" in catalogs
    assert all("review-provenance-v1" in role["required_features"] for role in build_agent_skills.ROLE_METADATA.values())
    assert "review-provenance-v1" in agent_contract_features(include_skill_bundles=True)


@pytest.mark.contract
def test_generated_submission_contract_includes_canonical_progress() -> None:
    fields = _operation("submit")["rest"]["body"]["fields"]
    assert {field["name"]: field["required"] for field in fields} == {
        name: field.is_required() for name, field in AgentWorkSubmit.model_fields.items()
    }


@pytest.mark.contract
def test_generated_usage_contract_matches_the_registered_schema() -> None:
    fields = _operation("execution-usage-write")["rest"]["body"]["fields"]
    assert {field["name"]: field["required"] for field in fields} == {
        name: field.is_required() for name, field in ExecutionUsageWrite.model_fields.items()
    }


REVIEW_AND_RELEASE_BODY_MODELS = {
    model.__name__: model
    for model in (AgentMergeClose, AgentHarnessSession, AgentRecoveryRelease, AgentRetainedEstimate, AgentActorDrain)
}
REVIEW_AND_RELEASE_OPERATIONS = (
    "merge-approval",
    "merge-close",
    "review-harness-session",
    "run-harness-session",
    "recovery-release",
    "recovery-estimate",
    "actor-drain",
)


@pytest.mark.contract
@pytest.mark.asyncio
async def test_review_session_and_release_operations_match_live_rest_and_mcp() -> None:
    capability_features = set(
        agent_contract_features(include_skill_bundles=True, model_aware_routing_mode="enforced")
    )
    openapi_paths = main_app.openapi()["paths"]
    live_tools = {tool.name: tool for tool in await mcp.list_tools()}
    for operation_id in REVIEW_AND_RELEASE_OPERATIONS:
        operation = _operation(operation_id)
        rest = operation["rest"]
        live_rest = openapi_paths[rest["path"]][rest["method"].lower()]
        live_parameters = {
            (parameter["in"], parameter["name"]): parameter["required"]
            for parameter in live_rest.get("parameters", [])
        }
        for location, key in (
            ("path", "path_parameters"),
            ("query", "query_parameters"),
            ("header", "header_parameters"),
        ):
            declared = {parameter["name"]: parameter["required"] for parameter in rest[key]}
            live = {
                name: required
                for (where, name), required in live_parameters.items()
                if where == location and name != "X-Agent-API-Key"
            }
            assert declared == live, (operation_id, location)
        body = rest["body"]
        if body is None:
            assert "requestBody" not in live_rest, operation_id
        else:
            model = REVIEW_AND_RELEASE_BODY_MODELS[body["model"]]
            assert {field["name"]: field["required"] for field in body["fields"]} == {
                name: field.is_required() for name, field in model.model_fields.items()
            }, operation_id
            assert body["model"] in _schema_refs(live_rest["requestBody"]["content"]["application/json"]["schema"])
        tool_schema = live_tools[operation["mcp"]["tool"]].inputSchema
        live_required = set(tool_schema.get("required", []))
        assert {
            parameter["name"]: parameter["required"] for parameter in operation["mcp"]["parameters"]
        } == {name: name in live_required for name in tool_schema["properties"]}, operation_id

    # A feature that only GET /api/auth/me lists is declared as such, and nothing else is.
    for operation in build_agent_skills.ASSIGNED_WORK_V1_CONTRACT["operations"]:
        feature = operation.get("required_feature")
        if feature is None:
            continue
        if operation.get("feature_source") == build_agent_skills.SERVER_FEATURE_SOURCE:
            assert feature in SERVER_FEATURES and feature not in capability_features, operation["id"]
        else:
            assert feature in capability_features, operation["id"]


ROLE_GUIDES = sorted(SKILLS_ROOT.glob("*/**/*.md"))
# Refusal codes, contract fields and reason codes that read like tool names but are not tools.
NOT_TOOL_NAMES = {
    "agent_definition_blockers", "agent_definition_incomplete", "agent_id", "agent_protocol_required", "agent_readiness",
    "agent_ready",
    "agent_resource_not_found", "agent_team_ack_runtime_instance_mismatch",
    "agent_team_ack_runtime_instance_missing", "agent_team_actor_outside_topology", "agent_working_no_capacity",
    "agent_cost_allocation_missing", "agent_cost_allocation_reached", "agent_rows_not_dispatchable",
    "agent_profile_is_person", "agent_permission_denied", "agent_actor_id", "workspace_role_required",
    "agent_validation_error",
}


@pytest.mark.contract
@pytest.mark.asyncio
async def test_role_guidance_names_only_live_tools_routes_and_arguments() -> None:
    live = {}
    for path, methods in main_app.openapi()["paths"].items():
        live.setdefault(re.sub(r"\{[^}]+\}", "{}", path), set()).update(method.upper() for method in methods)
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    problems = []
    for guide in ROLE_GUIDES:
        text = guide.read_text(encoding="utf-8")
        name = guide.relative_to(SKILLS_ROOT).as_posix()
        for tool in set(re.findall(r"\b((?:agent|workspace|system)_[a-z0-9_]+)\b", text)) - NOT_TOOL_NAMES:
            if tool not in tools:
                problems.append(f"{name}: no tool {tool}")
        for tool, arguments in re.findall(r"\b((?:agent|workspace)_[a-z0-9_]+)\(([^()]*)\)", text):
            names = [part.strip().rstrip("?!") for part in arguments.split(",") if part.strip()]
            if tool in tools and all(re.fullmatch(r"[a-z_]+", part) for part in names):
                missing = set(names) - set(tools[tool].inputSchema["properties"])
                if missing:
                    problems.append(f"{name}: {tool} has no argument {sorted(missing)}")
        for method, path in re.findall(
            r"(?<![|])\b(GET|POST|PUT|PATCH|DELETE)\s+`?(/api/[A-Za-z0-9_\-/{}.]+)(?![\[|])", text
        ):
            path = path.split("?")[0].rstrip(".,;:)`")
            if path.count("{") == path.count("}") and method not in live.get(re.sub(r"\{[^}]+\}", "{}", path), set()):
                problems.append(f"{name}: no route {method} {path}")
    assert not problems, problems


@pytest.mark.contract
def test_role_guidance_separates_a_held_approval_from_acceptance() -> None:
    reviewer = {
        path: _normalized(f"agent-skills/workchord-reviewer/{path}")
        for path in ("SKILL.md", "references/api-and-mcp.md", "references/review-packet-and-verdict.md")
    }
    pm = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    for text in (*reviewer.values(), pm):
        # The pass is conditional on the verified merge, never unconditional.
        assert "A pass returns `task.is_accepted=true`." not in text
        assert "Review and close are one step" not in text
        assert "merge_approval" in text and "agent_close_review_after_merge" in text
    for hold in set(delivery_merge_gate._MESSAGES) - {"commit_unknown"}:
        for text in (reviewer["references/api-and-mcp.md"], pm):
            assert f"`{hold}`" in text, hold
    for field in ("close_ready", "stale_reasons", "approval_id", "merge-approval-receipt-v1"):
        assert field in reviewer["references/api-and-mcp.md"], field
    assert "hold_for_merge" in pm and "delivery_merge_pending" in pm
    assert "Do not report it as accepted" in pm and "direct closure is not acceptance" in _normalized(
        "agent-skills/workchord-pm/SKILL.md"
    )


@pytest.mark.contract
def test_role_guidance_states_the_session_and_recovery_limits_the_server_enforces() -> None:
    from app.agent_contract import AGENT_CONTRACT_FEATURES
    from app.schemas.agent import MAX_ASSIGNMENT_HARNESS_SESSIONS, MAX_RUN_HARNESS_SESSIONS

    reviewer = _normalized("agent-skills/workchord-reviewer/references/api-and-mcp.md")
    worker = _normalized("agent-skills/workchord-worker/references/claim-run-and-task-state.md")
    assert f"at most {MAX_ASSIGNMENT_HARNESS_SESSIONS} sessions" in reviewer
    assert f"at most {MAX_RUN_HARNESS_SESSIONS} sessions" in worker
    assert "1 to 255 printable characters" in reviewer and "1 to 255 printable characters" in worker
    # These four are listed by GET /api/auth/me only, and the guidance says where to read them.
    for feature in ("agent-work-release-v1", "release-deployments-v1", "verification-harness-sessions-v1", "run-harness-sessions-v1"):
        assert feature in SERVER_FEATURES and feature not in AGENT_CONTRACT_FEATURES
    assert "GET /api/auth/me" in reviewer and "GET /api/auth/me" in worker


# Keys the guidance asks an agent to send or read that no server module spells out.
UNSPELLED_GUIDANCE_TOKENS = {
    "acceptance_matrix_proposal",
    "failing_assertion",
    "negative_controls",
    "plan_gaps",
    "scheduled_start_future",
}


@pytest.mark.contract
def test_role_guidance_refusal_codes_and_fields_exist_in_the_server() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for root in (REPOSITORY_ROOT / "backend" / "app", REPOSITORY_ROOT / "scripts")
        for path in root.rglob("*.py")
    )
    unknown = {}
    for guide in ROLE_GUIDES:
        for token in set(re.findall(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+)+)`", guide.read_text(encoding="utf-8"))):
            if token not in source and token not in UNSPELLED_GUIDANCE_TOKENS:
                unknown.setdefault(token, []).append(guide.relative_to(SKILLS_ROOT).as_posix())
    assert not unknown, unknown


ACCEPTANCE_MATRIX_COPIES = (
    "workchord-pm/references/verification-rework-and-recovery.md",
    "workchord-reviewer/references/review-packet-and-verdict.md",
    "workchord-worker/references/task-context-and-scope.md",
)


def _acceptance_matrix(relative: str) -> str:
    text = (SKILLS_ROOT / relative).read_text(encoding="utf-8")
    begin, end = "<!-- BEGIN SHARED: ACCEPTANCE-MATRIX -->", "<!-- END SHARED: ACCEPTANCE-MATRIX -->"
    assert text.count(begin) == text.count(end) == 1, relative
    return text[text.index(begin) : text.index(end)]


@pytest.mark.contract
def test_every_role_carries_the_same_acceptance_matrix() -> None:
    """A package cannot link to another role's files, so the three copies must never differ."""
    copies = {relative: _acceptance_matrix(relative) for relative in ACCEPTANCE_MATRIX_COPIES}
    assert len(set(copies.values())) == 1, "Change the acceptance matrix section in all three role packages together"
    # The section stands alone in each package: it links only to its own headings.
    section = next(iter(copies.values()))
    headings = {line[4:].lower().replace(" ", "-") for line in section.splitlines() if line.startswith("### ")}
    links = set(re.findall(r"\]\(([^)]+)\)", section))
    assert links and links <= {f"#{heading}" for heading in headings}


@pytest.mark.contract
def test_the_acceptance_matrix_example_would_pass_its_own_handoff_check() -> None:
    section = _acceptance_matrix(ACCEPTANCE_MATRIX_COPIES[0])
    template, result, example = (json.loads(block) for block in re.findall(r"```json\n(.*?)```", section, re.DOTALL))
    assert set(template) == set(example) and set(result) == {"acceptance_matrix"}
    assert {key for row in example["rows"] for key in row} == set(template["rows"][0])
    kinds: dict[str, set[str]] = {}
    for row in example["rows"]:
        assert all(row.values()), row
        kinds.setdefault(row["criterion"], set()).add(row["kind"])
    assert set(kinds) == set(re.findall(r"\*\*(K\d):\*\*", section)) == {"K1", "K2", "K3", "K4"}
    assert all(found == {"positive", "negative"} for found in kinds.values())
    assert len({row["id"] for row in example["rows"]}) == len(example["rows"])
    signatures = example["sign_off"]
    assert set(signatures) == {"reviewer", "pm"} and signatures["reviewer"]["actor"] != signatures["pm"]["actor"]
    for signature in signatures.values():
        assert (signature["version"], signature["brief_revision"]) == (example["version"], example["brief_revision"])


@pytest.mark.contract
def test_repeated_rejection_guidance_matches_the_server_limit() -> None:
    from app.schemas.agent import MAX_AGENT_JSON_BYTES, MAX_AGENT_TEXT_LENGTH, AgentReworkHandoff
    from app.schemas.task_routing import DEFAULT_FAILED_RUN_LIMIT

    recovery = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    assert f"`brief.routing`, {DEFAULT_FAILED_RUN_LIMIT} when nothing else is set" in recovery
    assert f"The `reason` holds up to {MAX_AGENT_TEXT_LENGTH:,} characters" in recovery
    assert f"the whole `evidence` of a verdict up to {MAX_AGENT_JSON_BYTES:,} bytes" in recovery
    assert "rejected_candidates" in AgentReworkHandoff.model_fields and "`rejected_candidates`" in recovery


def _failed_check_guidance() -> tuple[str, dict[str, list[str]]]:
    """The PM's failed-check section as one line, and its class table by class name."""
    recovery = _read("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    section = recovery.split("### Classify a failed check before a rerun")[1].split("### Check the base before you merge")[0]
    rows = {name: cells.split(" | ") for name, cells in re.findall(r"^\| \*\*(.+?)\*\* \| (.+) \|$", section, re.MULTILINE)}
    return " ".join(section.split()), rows


@pytest.mark.contract
def test_failed_check_guidance_says_when_a_rerun_helps_and_keeps_the_first_failure() -> None:
    section, rows = _failed_check_guidance()
    assert set(rows) == {"Setup or infrastructure", "Exhausted time", "Suspected flaky", "Defect", "Unclassified"}
    rerun = {name: cells[1] for name, cells in rows.items()}
    assert rerun["Setup or infrastructure"].startswith("Useful when the cause is outside the change")
    assert rerun["Exhausted time"].startswith("Useful only when work moved on until the limit")
    assert "possible hang: investigate it as a defect" in rerun["Exhausted time"]
    assert rerun["Defect"].startswith("Not before an investigation.")
    assert "fails only in a certain order is reproducible" in rerun["Defect"]
    assert rerun["Unclassified"].startswith("Not as if it were flaky.")
    assert "A later green run does not erase it. Before any rerun" in section
    assert "A canceled or superseded run is neither a pass nor a failure" in section


@pytest.mark.contract
def test_failed_check_guidance_tracks_flaky_failures_and_names_the_required_checks() -> None:
    from app.services.github_status_service import GitHubStatusService

    section, rows = _failed_check_guidance()
    assert rows["Suspected flaky"][1] == "Once, after the record and a Triage item"
    assert "the URL of the failed run, the head, the first error and the reproduction" in section
    assert "At the second occurrence, stop rerunning" in section and "tell the project owner" in section
    recovery = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    assert "Required checks: <each name>, success, for <head>" in recovery
    reviewer = _normalized("agent-skills/workchord-reviewer/references/review-packet-and-verdict.md")
    assert "Name in your verdict each required check that succeeded for that head, with its run link" in reviewer

    def state(conclusion: str) -> str:
        runs = {"check_runs": [{"status": "completed", "conclusion": conclusion}]}
        return GitHubStatusService.checks_from_runs(runs)["checks_state"]

    # What the guidance says about the one state WorkChord keeps.
    assert {state("cancelled"), state("timed_out")} == {"failure"} and state("skipped") == "success"
    assert "`failure` also covers a canceled or timed-out check, `success` also covers a skipped one" in section


@pytest.mark.contract
@pytest.mark.asyncio
async def test_close_out_and_refusal_guidance_matches_the_server() -> None:
    """The reopen command, the root blocker and the capacity refusal fields are what the PM guidance names."""
    from typing import get_args

    from app.schemas.task import TaskBatchUpdateRequest, TaskUpdate
    from app.schemas.task_domain import RootBlocker, TaskAction, TaskActionBlocker, TaskActionRequest
    from app.services.delivery_dependency_service import reopen_step

    pm = _normalized("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    recovery = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    api = _normalized("agent-skills/workchord-pm/references/api-and-mcp.md")

    # `reopen` is a task command and takes the payload the hold carries; the guidance names the same tools.
    assert "reopen" in get_args(TaskAction) and {"expected_version", "reason"} <= set(TaskActionRequest.model_fields)
    task = type("Held", (), {"id": 7, "version": 3})()
    action, command = reopen_step(task)
    assert set(command) == {"rest", "mcp", "mcp_arguments", "payload", "authority"}
    assert command["rest"] == "POST /api/tasks/7/commands" and command["mcp"] == "agent_apply_task_command"
    assert "work:execute" not in action and "PUT /api/tasks/7/status cannot move a closed task" in action
    assert "planning:write and the manager role" in action
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    assert set(tools["agent_apply_task_command"].inputSchema["properties"]) == {"task_id", "payload"}
    for text in (recovery, api):
        assert "agent_apply_task_command" in text and "planning:write" in text and "manager role" in text
        assert "does not need `work:execute`" in text
    for field in ("hold.command.payload", "hold.command.mcp_arguments", "expected_version"):
        assert field in recovery, field

    # The root blocker is carried by the actions read exactly as the guidance lists it.
    assert set(RootBlocker.model_fields) == {"task_id", "title", "code", "message", "next_action"}
    assert "root_blocker" in TaskActionBlocker.model_fields
    for field in (*RootBlocker.model_fields, "root_blocker", "dependencies_incomplete", "dependency_not_complete",
                  "execution_dates_missing"):
        assert field in pm, field

    # The batch update takes an iteration revision and cannot write dates, as the guidance says.
    assert "expected_revision" in TaskBatchUpdateRequest.model_fields
    assert not {"start_date", "end_date"} & set(TaskUpdate.model_fields)
    assert "is refused with `409 dates_set_by_scheduler`, and the task stays unchanged" in pm

    # The capacity refusal carries the fields the guidance lists, and the routes it names exist.
    source = (REPOSITORY_ROOT / "backend" / "app" / "services" / "capacity_service.py").read_text(encoding="utf-8")
    for field in ("profile_name", "date_ranges", "iterations", "hidden_iteration_count"):
        assert f'"{field}"' in source and f"`{field}`" in pm, field
    live = set(main_app.openapi()["paths"])
    assert "/api/team-member-profiles/{profile_id}/capacity" in live
    assert "/api/iterations/{iteration_id}/tasks/batch-update" in live


def _release_notes_guidance() -> tuple[str, str, str, str]:
    """The close order, the PM comparison, the reviewer's section and its evidence example."""
    recovery = _read("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    order = recovery.split("### Close a release")[1].split("### Compare the release notes with the merged changes")[0]
    comparison = recovery.split("### Compare the release notes with the merged changes")[1].split("\n## ")[0]
    reviewer = _read("agent-skills/workchord-reviewer/references/review-packet-and-verdict.md")
    review = reviewer.split("\n## Review Release Notes")[1].split("\n## Recheck After Your Verdict")[0]
    example = re.search(r"```json\n(.*?)```", review, re.DOTALL).group(1)
    return " ".join(order.split()), " ".join(comparison.split()), " ".join(review.split()), example


@pytest.mark.contract
def test_release_note_review_catches_overstated_omitted_and_summary_only_claims() -> None:
    _, comparison, review, _ = _release_notes_guidance()
    assert "Only `change` supports a claim." in comparison and "`summary`, `title` or `report`" in comparison
    assert "has to hold for everything it names" in comparison
    assert "The author traces every change back to the notes." in comparison
    assert "or with the reason why it has none" in comparison
    assert "what an operator has to do, what a client or integration notices, and fixes" in comparison
    assert "Correct or remove unsupported text; do not soften it." in comparison
    assert "List what people notice before you read the matrix." in review
    assert "The matrix says where the author looked. It is not evidence" in review
    for defect in ("an overstated claim", "an omitted change", "rests only on a summary, a title or a report"):
        assert defect in review.split("**Request changes**")[1], defect
    assert "Unsupported text is corrected or removed" in review
    skill = _normalized("agent-skills/workchord-reviewer/SKILL.md")
    assert "review-packet-and-verdict.md#review-release-notes" in skill


@pytest.mark.contract
def test_release_note_verdict_precedes_publication_and_later_changes_reopen_it() -> None:
    order, comparison, review, _ = _release_notes_guidance()
    assert order.index("**Have the release notes compared.**") < order.index("**Cut from a green base.**")
    assert "Publication waits for that pass." in order
    assert "the tag needs the cut and the passed release notes" in order
    assert "differs from the model of every run that wrote or changed the notes" in comparison
    assert "Another client, session or effort setting of the same model is not another model." in comparison
    assert "That review is the one record of the comparison." in comparison
    assert "the SHA-256 digest of the text exactly as it will be published" in comparison
    assert "the evidence names your digest and both commits" in comparison
    assert "A changed text, or a later change of behavior" in comparison
    assert "reopens the comparison for what changed" in comparison
    assert "give its `tag` and `provider_release` decisions only after the pass" in comparison
    assert "Your verdict covers that text and that range only." in review
    assert "release notes that an independent reviewer on another model passed" in _normalized(
        "agent-skills/workchord-pm/SKILL.md"
    )


@pytest.mark.contract
def test_release_note_guidance_matches_the_server_and_the_release_command() -> None:
    from app.cli import iteration_release
    from app.schemas.agent import AgentReviewVerdict
    from app.schemas.agent_run_read import AgentRunReadItem
    from app.services.agent_work_service import AgentWorkService

    _, comparison, review, example = _release_notes_guidance()

    # The verdict keeps the example as written, with the reviewer's model beside it.
    evidence = json.loads(example)
    verdict = AgentReviewVerdict(assignment_id=1, verdict="pass", expected_task_version=1,
                                 observed_model="model-y", evidence=evidence)
    assert verdict.evidence == evidence and AgentWorkService._review_findings(verdict.evidence) == []
    assert set(evidence["release_notes"]) == {"text_sha256", "previous_release_commit", "release_commit"}
    service = (REPOSITORY_ROOT / "backend/app/services/agent_work_service.py").read_text(encoding="utf-8")
    for event in ("agent.verification_verdict", "agent.verification_approval"):
        assert f'"{event}"' in service and f"`{event}`" in comparison, event

    # The author's model is read from the fields a run carries.
    for field in ("resolved_model_id", "model"):
        assert field in AgentRunReadItem.model_fields
        assert f"`{field}`" in comparison and f"`{field}`" in review, field

    # The command takes late tasks apart from required ones, publishes after the tag,
    # and reads a published text with line feeds whatever it was written with.
    source = Path(iteration_release.__file__).read_text(encoding="utf-8")
    assert 'plan.get("closeout_tasks"' in source and "`closeout_tasks`" in comparison
    assert {"tag", "provider_release"} <= set(iteration_release.STAGES)
    assert iteration_release.notes_sha256("a\r\nb\rc") == iteration_release.notes_sha256("a\nb\nc")
    assert "line-feed line endings" in comparison and "line-feed line endings" in review


def _urgent_work_guidance() -> tuple[str, str, str]:
    """The procedure for urgent work, its worked example, and the list of changes that stop issued work."""
    scheduling = _read("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    section = scheduling.split("\n## Add urgent work during an active iteration\n")[1].split("\n## ")[0]
    procedure, example = section.split("\n### Worked example: an urgent fix while two agents work\n")
    changes = scheduling.split("\n### Changes that make issued work stale\n")[1].split("\n### ")[0]
    return tuple(" ".join(part.split()) for part in (procedure, example, changes))


@pytest.mark.contract
def test_urgent_work_keeps_release_dates_commitments_and_the_report_in_view() -> None:
    procedure, example, _ = _urgent_work_guidance()
    steps = ["**Confirm the decision and your rights.**", "**Create the task complete:**", "**Preview, then apply.**",
             "**Add it to the release.**", "**Handle the commitments.**", "**Check it before dispatch.**",
             "**Report** in a [project update]"]
    assert [procedure.index(step) for step in steps] == sorted(procedure.index(step) for step in steps)
    assert "A worker or reviewer gets `403` and hands the request to the PM." in procedure
    assert "A `409` about changed task versions or inputs means someone edited meanwhile: preview again." in procedure
    assert "The list replaces the saved one" in procedure
    assert "A PM agent publishes only with the owner's recorded approval of these changes." in procedure
    assert "That the server may accept its key is not an approval." in procedure
    assert "When the preview still exceeds capacity or the publish is refused, do not work around it." in procedure
    assert "Nothing starts by itself." in procedure
    assert "each committed date that changed (before, from the dates you kept, and after)" in procedure
    # The committed dates of all unfinished work are read and compared before the publication, not after it.
    read_first = ("Before you publish, read the committed dates of every unfinished task of the iteration, "
                  "running and submitted ones included")
    comparison = [procedure.index("schedule/preview"), procedure.index(read_first),
                  procedure.index("keep them: publishing replaces them. Compare them with the dates in that preview"),
                  procedure.index("Give the commitment owner every commitment that would change."),
                  procedure.index("**Check it before dispatch.**")]
    assert comparison == sorted(comparison)
    assert comparison[3] < procedure.index("Publish with `POST") < comparison[4]
    assert "not only the new one or those that this calculation moves" in procedure
    # A busy agent: what the two reads answer, and what happens to its assignment with and without enforcement.
    assert "While its task runs, both reads answer `current_work_conflict`." in procedure
    assert "makes the reviewer check answer that too. The check is then `blocked`, not `eligible`." in procedure
    assert "Without enforced routing the server still accepts the assignment." in procedure
    assert "queue the assignment although the check is not `eligible`" in procedure
    assert "With enforced routing the server refuses to assign an agent whose task is running" in procedure
    # The example checks membership and saved dates, and reports the moved commitment and the decision.
    assert "reads back four" in example
    assert "dated 6 April and listed in Version 1.2" in example
    assert "The apply answers `409`" in example and "`committed_capacity_exceeded`" in example
    assert "two would change: the reminder's" in example
    assert "that of B's running export (6 to 8 becomes 1 to 5), though this calculation does not move the export" in example
    assert "approves both changes, and the PM publishes" in example
    assert "the reviewer check answers `blocked` with `current_work_conflict` and nothing else" in example
    assert "the PM queues the fix for A with the lowest `queue_rank`; A can begin it after submitting." in example
    update = example.split("The project update says:")[1]
    assert "decision and approval" in update and "(was 6 to 8), and the guest list export" in update
    assert "for 1 to 5 April (was 6 to 8)" in update
    remedies = _normalized("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    # The other places that lead to a publication or a dispatch say the same and point to the procedure.
    link = "[Add urgent work during an active iteration](#add-urgent-work-during-an-active-iteration)"
    assert ("Before you publish, read and compare the committed dates of the unfinished tasks and get the "
            f"commitment owner's recorded approval for every one that changes, as in step 5 of {link}.") in remedies
    assert ("The one exception lets you queue an assignment anyway: without enforced routing, when "
            "`current_work_conflict` is the only blocker because work already running or queued has only to finish "
            f"(step 6 of {link}).") in remedies
    assert ("an ineligible reviewer stops the handoff; the linked check names the one exception, for work that has "
            "only to finish.") in _normalized("agent-skills/workchord-pm/SKILL.md")
    assert "Auto-Schedule" not in remedies
    assert "#add-urgent-work-during-an-active-iteration" in _read("agent-skills/workchord-pm/SKILL.md")


def _change_lists() -> tuple[str, list[str], dict[str, list[str]], str]:
    """The rule for edits during issued work, the entries of the safe list, the table of examples and what follows it."""
    scheduling = _read("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    section = scheduling.split("\n### Changes that make issued work stale\n")[1].split("\n### ")[0]
    rule, rest = section.split("\n**Safe list.**")
    safe, table = rest.split("\n| Change | What goes stale |\n")
    opening, entries = safe.split("\n\n", 1)
    entries, introduction = entries.split("\n\n", 1)
    bullets = [" ".join(part.split()) for part in re.split(r"(?m)^- ", entries) if part.strip()]
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in table.split("\n\n")[0].splitlines()[1:]]
    after = " ".join(table.split("\n\n", 1)[1].split())
    words = " ".join(f"{rule} {opening} {introduction}".split())
    return words, bullets, {row[0]: row[1:] for row in rows}, after


@pytest.mark.contract
def test_every_edit_stops_issued_work_unless_it_is_on_the_observed_safe_list() -> None:
    words, safe, table, after = _change_lists()
    # The rule comes first and names everything that it covers; the list is only its exception.
    rule = re.search(r"Treat every edit of (.+?) as one that stops issued work, unless the safe list", words)
    assert rule, words
    for owner in ("a task", "its parents", "project", "iteration", "milestones", "people", "calendar", "links",
                  "every record added to them"):
        assert owner in rule.group(1), owner
    assert re.search(r"These were observed, without enforced routing.*Treat anything not named here as unsafe", words)
    assert "The table is not complete." in words
    enforced = words.split("With enforced routing, do not rely on this list:")[1]
    assert re.search(r"read each issued assignment back with `GET /api/agent/tasks/\{task_id\}/context"
                     r"\?assignment_id=\{assignment_id\}` \(no MCP tool returns this\)", enforced), enforced
    assert "`assignment_task_version_stale` in `blocker_codes` means that it stopped" in enforced

    # Assigning planned work and reviews goes on while other work is issued.
    assert ("unless the safe list below names it. Handing out work, such as a review after a submission or the "
            "assignment of a planned task, is dispatch, not an edit.") in words
    # What counts as issued work includes submitted work and its review.
    assert "Issued work is a running or queued assignment, or submitted work and its review." in words
    # The list is exactly the steps of the urgent-work procedure. It names no edit of any other existing task, so
    # a new entry or a removed limit fails here.
    assert safe == [
        "for a new task of its own: no parent, no subtasks, in no milestone, and no task waits for it. Until its "
        "first assignment you may add it, change it, make it wait for another task with `depends_on` and record its "
        "owner's approval and routing assessment; then make that first assignment. From then on it has issued work "
        "itself, and the rule holds for it as for every other task;",
        "applying the schedule, or publishing it with a rebaseline reason (for enforced routing and older servers, "
        "see [Queued assignments after a change](#queued-assignments-after-a-change));",
        "creating, editing or archiving a release;",
        "a project update.",
    ]
    for limit in ("no parent", "no subtasks", "in no milestone", "no task waits for it",
                  "Until its first assignment", "wait for another task with `depends_on`",
                  "From then on it has issued work itself"):
        assert limit in safe[0], limit
    # Nothing outside the list's entries, such as a condition about other tasks, widens it.
    assert "One condition" not in words
    assert not re.search(r"\b(except|unless|also safe)\b", words.split("Treat anything not named here as unsafe")[1])

    (task_row,) = [cells for name, cells in table.items() if name.startswith("On the task:")]
    assert task_row[0].startswith("The issued work of this task.")
    (parent_row,) = [(name, cells) for name, cells in table.items() if name.startswith("On a parent task")]
    assert "at any level above" in parent_row[0]
    assert "observed with title, brief, labels and a new `depends_on`" in parent_row[0]
    assert parent_row[1][0] == (
        "The issued work of every subtask below it. Work that waits for the delivery of a finished subtask below "
        "cannot start or be accepted until that subtask is accepted again.")
    assert any(name.startswith("A document or pull request link added, edited or removed") for name in table)
    recovery = after.split("**When it cannot wait for a run.**")[1]
    again = recovery.split("After an edit above a finished subtask whose delivery other work waits for, a requeue is not "
                           "enough.")[1]
    steps = ["Tell those workers to stop", "[reopen the subtask](", "(this stops their work)", "assign it as `rework`",
             "have it accepted again.", "Then requeue the runs and create the queued assignments again."]
    assert [again.index(step) for step in steps] == sorted(again.index(step) for step in steps)
    assert "Submitted work cannot pass a new review (`brief_evidence_stale`): the reviewer returns it." in again
    assert re.search(r"refuses a subtask under running or submitted work", after)

    # The other places that speak of edits send the reader to the same rule.
    scheduling = _normalized("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    assert ("Treat any other edit as making it stale, unless the [safe list](#changes-that-make-issued-work-stale) "
            "names it.") in scheduling
    assert ("treat every edit that is not on the [safe list](assignment-scheduling-and-delivery-control.md"
            "#changes-that-make-issued-work-stale) the same way") in _normalized(
                "agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    assert "many changes of the iteration" not in scheduling and "Many other edits" not in scheduling


@pytest.mark.contract
def test_instructions_that_edit_records_during_work_send_the_reader_to_the_safe_list() -> None:
    folder = "agent-skills/workchord-pm/references/"
    scheduling = _normalized(folder + "assignment-scheduling-and-delivery-control.md")
    verification = _normalized(folder + "verification-rework-and-recovery.md")
    mapping = _normalized(folder + "plan-mapping-and-roadmap.md")
    capacity = _normalized(folder + "team-capacity-and-calendar.md")
    skill = _normalized("agent-skills/workchord-pm/SKILL.md")
    far = "assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)"
    # A project record is edited only while nothing is issued; a project update is not such an edit.
    for text in (skill, verification):
        clause = re.search(r"An edit of the project, such as of its status or dates, \[stops its issued work\]"
                           r"\((?:references/)?" + re.escape(far) + r": make it when none is issued[.;] "
                           r"[Aa] project update is safe", text)
        assert clause, text[:80]
    assert ("edit the project only while none of its work is issued, because that [stops issued work](" + far
            + "; a project update is safe") in mapping
    assert "a later edit of these fields [stops issued work](" + far in capacity
    assert "check each edit against the [safe list](" + far + " while work is issued" in capacity
    # What the list does not name, another part of the skill does only at a stated time.
    later = "once the affected runs have submitted and their reviews are recorded."
    intake = _normalized(folder + "intake-planning-and-task-briefs.md")
    assert (f"The [safe list]({far} has this record only for a new task of its own: otherwise make it before you "
            f"dispatch, or {later}") in intake
    assert (f"None of the commands below is on the [safe list]({far}: make each change before you dispatch, or "
            f"{later}") in capacity
    assert f"It is not on the [safe list]({far}, so do it while no affected work is issued." in capacity
    assert "keeps existing task and assignment versions" not in capacity
    assert ("[Record an owner's approval](intake-planning-and-task-briefs.md#record-an-owners-approval) says when to "
            "record it.") in verification
    assert ("A later routing assessment comes just before the dispatch that needs it, such as a review after a "
            "submission.") in scheduling
    for text in (skill, verification, mapping):
        assert re.search(r"Change a milestone only then too[.:]", text), text[:80]
    assert "| `active`, then `completed` | Before its first task is dispatched; after its last task is Accepted |" in (
        mapping)
    assert ("Set a milestone to `active` before its first task is dispatched and to `completed` after its last task "
            "is Accepted.") in verification
    # So the project is set active just before the first dispatch, not once a run of it is live.
    assert "Set project `status` to `active` just before its first dispatch" in verification
    assert "| `planned` → `active` | Just before the first dispatch of the project |" in mapping
    assert "Use `planned` until just before the first dispatch, then `active`" in capacity
    # A link added by hand is an edit too, also while only a review is queued.
    assert "but not while the task has a queued or running assignment, a review included" in verification
    assert "only while the task has no queued or running assignment, a review included" in verification
    assert "only while that task has no queued or running assignment" in verification
    assert "after its worker has submitted and before you assign its review" in verification
    assert "execution run is active" not in verification
    # The fixes of a plan while work runs.
    assert "as when applying the schedule gives the missing dates, make it in the same control-loop pass" in scheduling
    assert ("Hold any other edit, such as of an assignee or a milestone, until the time that [Changes that make "
            "issued work stale](#changes-that-make-issued-work-stale) gives for it.") in scheduling
    assert ("checking each against the [safe list](#changes-that-make-issued-work-stale) while work is "
            "issued") in scheduling


@pytest.mark.contract
def test_every_instruction_to_change_a_plan_during_work_names_the_timing() -> None:
    folder = "agent-skills/workchord-pm/references/"
    near = "[Changes that make issued work stale](#changes-that-make-issued-work-stale)"
    path = "assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)"
    far = f"[Changes that make issued work stale]({path}"
    scheduling = _normalized(folder + "assignment-scheduling-and-delivery-control.md")
    verification = _normalized(folder + "verification-rework-and-recovery.md")
    # One rule in the skill covers every step of the role that adds or edits a record.
    assert ("While any work is issued (a running or queued assignment, or submitted work and its review), add or edit "
            "a task, milestone, project, iteration, person, calendar or link only as [Changes that make issued work "
            f"stale](references/{path} says. This holds for every step of this skill and its references that does "
            "so, whether or not the step repeats it.") in _normalized("agent-skills/workchord-pm/SKILL.md")
    for statement in (
        # Choosing no candidate, mitigating a schedule, a missing date, postponing and re-planning.
        f"While work is issued, time each such change as {near} says.",
        f"While work is issued, each of these edits waits for the time that {near} gives.",
        "While work is issued, check the correction against the [safe list](#changes-that-make-issued-work-stale).",
        "Either one is an edit that the [safe list](#changes-that-make-issued-work-stale) does not name: besides the "
        "task's own work it can stop other issued work, so first tell those workers",
        f"and while work is issued only as {near} says.",
    ):
        assert statement in scheduling, statement
    assert f"while work is issued, [time it]({path}." in _normalized(folder + "plan-mapping-and-roadmap.md")
    assert (f"Setting it edits the brief, which can [stop issued work]({path}."
            ) in _normalized(folder + "intake-planning-and-task-briefs.md")
    assert (f"A row added or changed [stops issued work]({path} in every iteration where the person has a row."
            ) in _normalized(folder + "team-capacity-and-calendar.md")
    assert ("added [only while no work on the task is queued or running](verification-rework-and-recovery.md"
            "#link-the-pull-request-when-it-opens)") in _normalized(folder + "system-map-and-authority.md")
    for statement in (
        "Reopening also stops issued work that waits for the task: tell those workers first",
        f"when the decision changed (for other issued work, see {far}).",
        f"Where other work is issued below this task or waits for it, the change can stop that work: see {far}.",
        f"A link or prerequisite added to a task [stops issued work]({path}.",
    ):
        assert statement in verification, statement


@pytest.mark.contract
def test_recorded_pull_request_updates_are_described_where_links_are() -> None:
    verification = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    links = verification.split("### Link the pull request when it opens")[1].split("### Read the GitHub")[0]
    assert ("An update of a pull request that was linked when a running attempt began keeps that attempt current; its "
            "submission must then deliver the recorded head.") in links
    assert "A catch-up whose read fails, and an update that triggers a status rule, stop a running attempt." in links
    assert ("A recorded update also stops a queued review or assignment: run catch-up before you create one, or "
            "cancel the stale one and create it again.") in links
    _, safe, table, _ = _change_lists()
    # It is no planning edit, so the list of safe edits does not name it; the table of examples points to it.
    assert not any("pull request" in entry for entry in safe)
    (row,) = [name for name in table if name.startswith("A document or pull request link")]
    assert "(verification-rework-and-recovery.md#link-the-pull-request-when-it-opens)" in row


@pytest.mark.contract
def test_urgent_work_steps_keep_issued_work_out_of_harm() -> None:
    procedure, example, _ = _urgent_work_guidance()
    assert "change nothing that the [safe list](#changes-that-make-issued-work-stale) does not name." in procedure
    create = procedure.split("**Create the task complete:**")[1].split("**Preview, then apply.**")[0]
    assert "Keep it a task of its own, as the [safe list](#changes-that-make-issued-work-stale) describes." in create
    assert ("When it needs a parent or a milestone, create it there only while no issued work is on or below that "
            "parent, and none waits for the parent, a task above it or the milestone, directly or through other "
            "tasks.") in create
    assert "Treat edits of parents, the project, the iteration, people and calendars as stopping issued work" in create
    commitments = procedure.split("**Handle the commitments.**")[1].split("**Check it before dispatch.**")[0]
    assert re.search(r"that preview, which also nests subtasks and can date a parent that has no commitment", commitments)
    assert "give the new task later days (its `min_start_date`, before you assign it)" in commitments
    assert ("Deferring or editing other work is not on the [safe list](#changes-that-make-issued-work-stale): time "
            "it as said there.") in commitments
    assert "Check a remedy against the safe list too." in commitments
    assert "Finished work that is not yet accepted can still hold the days." in commitments
    dispatch = procedure.split("**Check it before dispatch.**")[1]
    assert "Give the urgent assignment the lowest `queue_rank`" in dispatch
    assert ("[postpone](#stop-work-by-postponing-it) the running task, which stops it and can stop work that waits "
            "for it.") in dispatch
    assert "adding a row stops issued work" in dispatch
    # The example does not suggest that any edit of a task leaves the running attempts alone.
    assert "someone re-estimated a planned task meanwhile" in example


@pytest.mark.contract
def test_changes_that_stop_issued_work_say_when_to_make_them_and_how_to_recover() -> None:
    _, _, changes = _urgent_work_guidance()
    for stopping in ("title, estimate, priority, labels, assignee", "a request source linked",
                     "On the project: an edit of it, such as its name, description, status, target date or time zone",
                     "every task in every iteration of the project",
                     "On the iteration: an edit such as its name or description, or an earlier end date",
                     "a row added, edited or removed, time off, an absence, or an edit of their profile",
                     "every iteration where that person has a row",
                     "also when the edit is made for another iteration",
                     "On a calendar: its name or holidays", "every iteration that uses the calendar",
                     "a later iteration end date"):
        assert stopping in changes, stopping
    assert "Before you dispatch. Once work is issued, wait until the affected runs have submitted" in changes
    assert "cancel each stale review assignment and create it again" in changes
    recovery = changes.split("**When it cannot wait for a run.**")[1]
    assert recovery.index("stop and keep its work") < recovery.index("Make the change.") < recovery.index(
        "`agent_requeue_recovery`") < recovery.index("The worker begins again and submits.")


@pytest.mark.contract
@pytest.mark.asyncio
async def test_urgent_work_guidance_matches_the_server() -> None:
    from app.schemas.agent_planning import AgentScheduleCommand
    from app.schemas.gantt import ScheduleApplyRequest
    from app.schemas.release import ReleaseUpdateRequest
    from app.schemas.task import TaskCreate
    from app.services.execution_planning_window import PLANNING_ONLY_FIELDS

    procedure, _, changes = _urgent_work_guidance()

    # What the task is created with, what an apply sends, and what the release update takes.
    assert {"brief", "effort_hours", "priority", "assignee_id"} <= set(TaskCreate.model_fields)
    assert set(AgentScheduleCommand.model_fields) == {"expected_task_versions", "expected_input_digest"}
    for field in AgentScheduleCommand.model_fields:
        assert f"`{field}`" in procedure, field
    assert "task_ids" in ReleaseUpdateRequest.model_fields

    # Only the plan's publication takes a reason; the agent apply has none.
    assert "rebaseline_reason" in ScheduleApplyRequest.model_fields
    scheduler = (REPOSITORY_ROOT / "backend/app/services/scheduler_service.py").read_text(encoding="utf-8")
    shortest = (re.search(r"MIN_LENGTH = (\d+)", scheduler)
                or re.search(r"len\(rebaseline_reason\.strip\(\)\) < (\d+)", scheduler))
    assert f"at least {shortest.group(1)} characters" in procedure

    paths = main_app.openapi()["paths"]
    assert "put" in paths["/api/releases/{release_id}"]
    for path in ("/api/iterations/{iteration_id}/schedule", "/api/iterations/{iteration_id}/schedule/preview"):
        assert "post" in paths[path] and f"`POST {path}`" in procedure, path
    listing = "/api/iterations/{iteration_id}/tasks"
    assert "get" in paths[listing] and f"`GET {listing}`" in procedure
    from app.schemas.task import TaskResponse

    assert {"baseline_start_date", "baseline_end_date", "children"} <= set(TaskResponse.model_fields)

    # The named tools exist, and no tool changes a release's tasks.
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    for name in ("agent_preview_schedule", "agent_apply_schedule", "agent_list_recovery_tasks", "agent_requeue_recovery"):
        assert name in tools and f"`{name}`" in procedure + changes, name
    assert not [name for name, tool in tools.items()
                if "release" in name and '"task_ids"' in json.dumps(tool.inputSchema)]

    # The reading for enforced routing exists, and the task context tool does not offer it.
    context = paths["/api/agent/tasks/{task_id}/context"]["get"]
    assert "assignment_id" in {parameter["name"] for parameter in context["parameters"]}
    assert "assignment_id" not in tools["agent_get_task_context"].inputSchema["properties"]
    assert PLANNING_ONLY_FIELDS == {"milestone_id"}
    server = "".join(path.read_text(encoding="utf-8") for path in sorted((REPOSITORY_ROOT / "backend/app").rglob("*.py")))
    for code in ("brief_evidence_stale", "capacity_adjustment_in_use", "capacity_owner_missing",
                 "committed_capacity_exceeded", "task.execution_planning_window", "current_work_conflict",
                 "routing_selection_ineligible", "runtime_acknowledgement_stale", "assignment_task_version_stale"):
        assert code in server and f"`{code}`" in procedure + changes, code


def _forecast_guidance() -> tuple[str, str, str]:
    """The forecasting method, its worked example, and the record of forecast against observed."""
    scheduling = _read("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    section = scheduling.split("\n## Forecast elapsed time\n")[1].split("\n## ")[0]
    method, rest = section.split("\n### Worked example: two batches with equal effort\n")
    example, record = rest.split("\n### Record forecast against observed\n")
    return method, example, record


def _table(text: str, header: str) -> dict[str, list[str]]:
    """The rows of the Markdown table under the last ``header``, by their first cell."""
    lines = text.split(header + "\n")[-1].split("\n\n")[0].splitlines()[1:]
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    return {row[0]: row[1:] for row in rows}


def _span(cell: str) -> tuple[int, int]:
    low, high = re.match(r"(\d+)–(\d+)", cell).groups()
    return int(low), int(high)


def _reserved_days(rows: int, tasks_per_row: int) -> int:
    """Working days the scheduler reserves for 2-hour tasks on rows with 6.4 productive hours a day."""
    days = [date(2027, 3, 1) + timedelta(days=offset) for offset in range(14)]
    used = set()
    for member_id in range(rows):
        row = MemberSchedule(member_id=member_id, member_name="row", capacity_days=10,
                             working_dates=[day for day in days if day.weekday() < 5], productivity_factor=0.8)
        for task_id in range(tasks_per_row):
            start = row.find_uninterrupted_slot(days[0], 1)
            used.update(row.allocate(start, 1, task_id, required_hours=2.0))
    return len(used)


@pytest.mark.contract
def test_forecast_example_can_be_recomputed_from_the_figures_it_states() -> None:
    _, example, record = _forecast_guidance()
    observed = _table(example, "| Observed | Low to high | From |")
    forecast = _table(example, "| Forecast | Batch A | Batch B |")
    figure = lambda name: _span(observed[name][0])
    times = lambda count, span: (count * span[0], count * span[1])
    add = lambda *spans: (sum(low for low, _ in spans), sum(high for _, high in spans))

    x, y = figure("Preparation of one task, runtime X"), figure("Preparation of one task, runtime Y")
    ci, fix = figure("One CI run with its queue"), figure("One fix between two review rounds")
    merge, rounds = figure("Merge and main checks of one batch"), figure("Review rounds of one batch")
    lane_x, lane_y = times(2, x), times(2, y)
    preparation = ((max(lane_x[0], lane_y[0]), max(lane_x[1], lane_y[1])), times(4, x))
    review = (figure("One review round, reviewer free"), figure("One review round, reviewer shared and busy"))
    totals = []
    for column in (0, 1):
        stages = {
            "Preparation": preparation[column],
            "CI, 1 to 2 runs": (rounds[0] * ci[0], rounds[1] * ci[1]),
            "Review, 1 to 2 rounds": (rounds[0] * review[column][0], rounds[1] * review[column][1]),
            "Fix, 0 to 1": ((rounds[0] - 1) * fix[0], (rounds[1] - 1) * fix[1]),
            "Merge and main checks": merge,
        }
        for name, span in stages.items():
            assert _span(forecast[name][column]) == span, (name, column)
        totals.append(add(*stages.values()))
        assert _span(forecast["Total"][column]) == totals[column]
        assert forecast["Total"][column].endswith("plus what is not observed")
    assert totals == [(140, 360), (240, 630)]

    # Equal effort, but the task count per row decides the reserved days.
    flat = " ".join(example.split())
    assert "Each batch is four tasks of 2 hours, 8 hours of effort" in flat
    assert f"Each row reserves {_reserved_days(2, 2)} working days, the same two." in flat
    assert f"Its row reserves {_reserved_days(1, 4)} working days." in flat
    assert "neither promises completion on the same day" in flat

    revision = flat.split("Revision:")[1]
    spent = [int(value) for value in re.search(
        r"\(preparation (\d+), one CI run (\d+), one review round (\d+)\)", revision).groups()]
    rest = add(fix, ci, review[1], merge)
    assert f"after {sum(spent)} minutes" in revision and f"together {rest[0]}–{rest[1]}" in revision
    assert f"revised forecast is {sum(spent) + rest[0]}–{sum(spent) + rest[1]} minutes" in revision

    rows = _table(record, "| Stage or wait, worker | Forecast | Observed | Difference | Cause and evidence | Measure next |")
    unexplained = int(rows.pop("Unexplained")[1])
    whole = rows.pop("Whole batch, until merged, checked and accepted")
    assert rows.pop("A ready result until taken up")[:3] == ["not observed", "unknown", "unknown"]
    for name, (planned, actual, difference, *_) in rows.items():
        low, high = _span(planned)
        above = int(actual) - high
        assert difference == (f"{above} above" if above > 0 else "within") and int(actual) >= low, name
    assert [_span(rows[name][0]) for name in ("Preparation, worker 1 (beside worker 2)",
            "Preparation, worker 2 (the longer lane)")] == [lane_x, lane_y]
    recorded = sum(int(row[1]) for name, row in rows.items() if not name.startswith("Preparation, worker 1"))
    assert _span(whole[0]) == totals[0]
    assert int(whole[1]) == recorded + unexplained
    assert whole[2] == f"{int(whole[1]) - totals[0][1]} above"
    assert f"{int(whole[1])} − {recorded} = {unexplained} minutes are unexplained" in " ".join(record.split())


@pytest.mark.contract
def test_forecast_keeps_unrecorded_values_unknown_and_delays_and_usage_apart() -> None:
    method, _, record = (" ".join(part.split()) for part in _forecast_guidance())
    assert "never offer effort as a delivery promise" in method
    assert 'Without an observation write "not observed".' in method
    assert "Do not use the figure of another runtime or kind of supervision in its place" in method
    assert "do not turn effort hours into minutes" in method
    assert "Report provider usage (tokens, quota, cost) apart from time" in method
    delays = method.split("**Name each delay apart:**")[1].split("6. **State the forecast")[0]
    for delay in ("no client takes it up", "supplier limit", "reviewer is busy", "waits in its queue"):
        assert delay in delays, delay
    assert "only where both were observed" in delays
    assert "preparation by worker or profile" in record
    assert "is `unknown`, never zero and never copied from the forecast" in record
    assert "Give a cause only with its evidence, and say what to measure next." in record
    recovery = _read("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    closing = recovery.split("9. **List what stays open.**")[1].split("\n\n")[0]
    assert "#record-forecast-against-observed" in closing


def _release_triage_guidance() -> tuple[str, str, str]:
    """The first step of closing a release, the section it points to, and the blocking rule."""
    recovery = _read("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    order = recovery.split("### Close a release")[1].split("### Decide open Triage items before a release")[0]
    step = order.split("1. **Decide every open Triage item**")[1].split("2. **Check each batch rendered")[0]
    details = recovery.split("### Decide open Triage items before a release")[1].split("\n### ")[0]
    blocking = order.split("**Apply the blocking rule.**")[1].split("**Have the release notes compared.**")[0]
    return " ".join(step.split()), " ".join(details.split()), " ".join(blocking.split())


@pytest.mark.contract
def test_release_close_decides_every_open_item_before_the_candidate_and_the_go() -> None:
    from app.services.triage_service import TriageService

    step, details, blocking = _release_triage_guidance()
    # The step says when and what, is no longer than the longest other step, and points to the details.
    assert step.startswith("before you build the release candidate, early enough that a fix still fits")
    assert "A critical one joins this release with the owner's approval." in step
    assert ("Read the list again right before the go or no-go for the cut, and give neither while an item is "
            "undecided.") in step
    assert step.endswith("See [Decide open Triage items before a release](#decide-open-triage-items-before-a-release).")
    others = re.split(r"\*\*[A-Z][^*]+\.\*\*", _read(
        "agent-skills/workchord-pm/references/verification-rework-and-recovery.md").split("### Close a release")[1]
        .split("\nClosing tasks depend")[0])[1:]  # The first part is the text up to step 2, step 1 included.
    assert len(others) == 8 and len(step.split()) <= max(len(other.split()) for other in others)
    # Every status that is still open is read, snoozed items that are not due included, to the last page.
    query = "&".join(f"status={status}" for status in TriageService.OPEN_STATUSES)
    assert f"`GET /api/triage?{query}`" in details
    assert "Open means " + ", ".join(f"`{status}`" for status in TriageService.OPEN_STATUSES[:-1]) + (
        f" or `{TriageService.OPEN_STATUSES[-1]}`.") in details
    # Deciding moves items out of the list, so the pages are all read first.
    assert ("page by page with `offset` until a page is empty, and decide only then: each decision shifts the "
            "pages.") in details
    assert "a snoozed item that is not due stays out" in details
    assert "items without a project are missing and nothing says so, so ask the owner to check those." in details
    assert "Also ask the owner to move here any fault of another project that breaks this release." in details
    assert "Give each item of the release's project, and each without a project, one [recorded decision]" in details
    assert "the first of these that fits:" in details
    # What each decision other than a duplicate or a critical fault does.
    assert "**Not to be done:** decline it with the reason." in details
    assert ("**Another fault:** make it a task of the next bugfix release. Convert it into that release's iteration "
            "or, while it has none, into the project backlog") in details
    assert ("When there is no such release, create it first (`POST /api/projects/{project_id}/releases`), without "
            "dates.") in details
    assert "**A request for new work:** accept it or snooze it, with its next step." in details
    assert "Give the owner the decisions in a [project update](#publish-project-updates)." in details
    # The second reading, and what still counts as open.
    assert ("When you read the list again, decide what arrived since. An item that you snoozed until an answer is "
            "undecided.") in details
    assert "**One you cannot decide:** ask the owner, with all such questions in one list." in details
    assert "**Duplicate:** mark it, with its one target." in details
    # Age and priority do not make a critical item less critical, and it blocks the cut.
    assert ("**Critical**, however old and whatever its priority hint: a security or access fault, loss of data, a "
            "failed upgrade, a blocked main workflow, or a regression of this release. It joins this release."
            ) in details
    assert ("blocks the cut, and so does every other critical item of step 1: fix it, merge the fix on the gate, "
            "and confirm again.") in blocking
    assert ("Only the owner's recorded decision keeps a critical item that is no regression out of the release, and "
            "it then goes to the next bugfix release.") in blocking
    assert "such as an older one that is not critical, does not block the cut" in blocking
    assert "decide it as in step 1, and name it in the final project update." in blocking
    closing = _normalized("agent-skills/workchord-pm/references/verification-rework-and-recovery.md").split(
        "Closing tasks depend on each other")[1].split("### ")[0]
    assert "the cut needs the final confirmation, the second reading of Triage in step 1 and a green base" in closing
    assert ("Before a release, decide every open item, as the first step of [Close a release]"
            "(verification-rework-and-recovery.md#close-a-release) says.") in _normalized(
                "agent-skills/workchord-pm/references/intake-planning-and-task-briefs.md")


@pytest.mark.contract
@pytest.mark.asyncio
async def test_release_triage_step_keeps_issued_work_and_asks_the_owner() -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.schemas.release import ReleaseUpdateRequest
    from app.schemas.triage import TriageConvertToTaskRequest, TriageDuplicateRequest

    _, step, _ = _release_triage_guidance()
    urgent = ("[Add urgent work during an active iteration](assignment-scheduling-and-delivery-control.md"
              "#add-urgent-work-during-an-active-iteration)")
    assert step.index("Ask the owner first, because the scope changes") < step.index(urgent)
    assert "A new target date or committed date needs the owner's approval too." in step
    assert "Its step 2 is here the conversion of the item" in step
    assert ("`tags` and `priority` included, or the item's are copied, and as `depends_on` what the fix waits "
            "for.") in step
    assert ("A critical fault is a duplicate only when the task or item that owns it is in this release or joins it, "
            "stays out by the owner's recorded decision, or has an accepted fix that this release already contains. "
            "First confirm that an accepted fix covers this report.") in step
    # Urgent work needs a running iteration.
    assert ("When no iteration of the release runs, first [create or choose one, and staff it]"
            "(team-capacity-and-calendar.md); a new row can [stop issued work]"
            "(assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).") in step
    assert ("Leave the request unlinked: a link [stops the target task's issued work]"
            "(assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)") in step
    assert ("Add the task with `PUT /api/releases/{release_id}`, sending that release's `task_ids` and the new one."
            ) in step

    # A link is made only on request, and the conversion takes what the step tells the PM to send.
    assert TriageDuplicateRequest.model_fields["link_request_to_duplicate_task"].default is False
    assert {"iteration_id", "brief", "tags", "priority", "depends_on"} <= set(TriageConvertToTaskRequest.model_fields)
    assert "task_ids" in ReleaseUpdateRequest.model_fields

    # The routes and tools exist, and the standard PM scopes lack what the backlog tool asks for.
    paths = main_app.openapi()["paths"]
    for method, path in (("get", "/api/triage"), ("get", "/api/auth/me"),
                         ("post", "/api/triage/{triage_item_id}/convert-to-backlog"),
                         ("put", "/api/releases/{release_id}"), ("post", "/api/projects/{project_id}/releases")):
        assert method in paths[path], path
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    assert "statuses" in tools["workspace_list_triage_items"].inputSchema["properties"]
    assert "workspace_convert_triage_to_task" in tools and "agent_convert_triage_to_backlog" in tools
    assert "its MCP tool needs `triage:write`, which the standard PM scopes lack" in step
    assert "triage:write" not in ROLE_SCOPE_PRESETS["pm-v1"]
    assert "planning:write" in ROLE_SCOPE_PRESETS["pm-v1"]


@pytest.mark.contract
def test_role_guides_agree_with_the_triage_step_of_a_release() -> None:
    skill = _normalized("agent-skills/workchord-pm/SKILL.md")
    # The summary keeps the order of the steps.
    assert ("in [Close a release](references/verification-rework-and-recovery.md#close-a-release): every open Triage "
            "item decided before the candidate is built and again before the go or no-go, a rendered check per batch"
            ) in skill
    assert ("a regression of this release or another critical item blocks the cut while a lesser older defect is "
            "filed") in skill
    assert "while an older defect is filed" not in skill
    # A task for a later release may have no iteration yet; every sentence that asked for one allows it.
    assert "work that a later release takes up may wait in the project backlog." in skill
    intake = _normalized("agent-skills/workchord-pm/references/intake-planning-and-task-briefs.md")
    assert "or a later release takes the work from the project backlog |" in intake
    assert "Before conversion into an iteration:" in intake
    assert "conversion into an iteration lacks a real one and an executable brief." in intake
    assert "Promote it to executable work only after selecting a real iteration" in _normalized(
        "agent-skills/workchord-pm/references/system-map-and-authority.md")
    for role in ("pm", "worker", "reviewer"):
        names = _read(f"agent-skills/workchord-{role}/references/workflow-and-names.md")
        (row,) = [line for line in names.splitlines() if line.startswith("| Convert |")]
        assert "in the project backlog for later" in row and "convert-to-backlog" in row, role


def _case_list_guidance() -> tuple[str, dict[str, str]]:
    """The worker's section on the list of cases as one line, and its table by kind of change."""
    worker = _read("agent-skills/workchord-worker/references/task-context-and-scope.md")
    section = worker.split("\n## Before You Build\n")[1].split("\n## ")[0]
    rows = dict(re.findall(r"^\| (.+?) \| (.+) \|$", section, re.MULTILINE))
    assert rows.pop("When the change") == "List"
    rows.pop("---", None)
    return " ".join(section.split()), rows


@pytest.mark.contract
def test_worker_lists_the_missing_cases_before_the_first_edit() -> None:
    section, rows = _case_list_guidance()
    assert "Before you edit, list the cases that the change has to decide, with expected results:" in section
    state = rows["Depends on a state, role, time or history"]
    for part in ("Every value the code can hold", "empty and missing included",
                 "every writer (other clients, imports, restores, jobs)", "the orders in which they can act",
                 "also between two reads behind one decision",
                 "changes undone again", "two quick actions beside the same two given slowly",
                 "records older than a new field"):
        assert part in state, part
    # What to compare is listed; how it must end comes from the criteria.
    assert "must end" not in state
    assert "turn exceptions round: refused or unknown unless a named fact proves otherwise" in rows[
        "Follows a rule with conditions or exceptions"]
    assert 'do not mean "not known"' in rows["Shows a value that can be missing"]
    changed = rows["Changes existing behavior"]
    assert changed.startswith("The same calls at the base and at your head, failing ones too")
    assert "the criterion that asks for each difference" in changed
    given = rows["Takes input from a person or another system"]
    assert "The most extreme value accepted, not only an invalid one" in given
    # The row names what to list. The result comes from the criteria, so an all-or-nothing import stays possible.
    assert "what a wrong type in another system's answer does to the rest" in given
    assert "must not fail" not in given
    lost = rows["Merges, de-duplicates or keeps one of several records"]
    assert lost.startswith("What is lost: two real things that look alike")
    assert "and a later one that differs" in lost
    assert rows["Tells somebody to do something"] == "Whether that step works for this reader in this state"
    assert rows["Reads more as data grows"] == "Queries or requests for few and for many records, at base and head"
    halfway = rows["Writes, or can stop halfway"]
    assert "What stays saved, and what the caller learns, when it is refused, interrupted or repeated" == halfway
    sentence = rows["Adds or changes a sentence in documentation, help, a message or your report"]
    assert sentence.startswith("What makes it true") and "both sides of each limit" in sentence
    assert ("Take each expected result from the contract or from the criteria, never from the code, "
            "also in a check script.") in section
    assert "Stop when another pass over the code brings no new case." in section
    assert "Keep the list in your evidence as `cases`, and ask the PM when the brief does not decide one." in section
    # The event needs a claim, so it follows the begin.
    assert ("When the assignment asks to check the list first: after you begin, record it in an `agent.checkpoint` "
            "event or send it to your coordinator, and wait.") in section
    skill = _normalized("agent-skills/workchord-worker/SKILL.md")
    assert ("Before the first edit, list the cases to decide, as in [Before You Build]"
            "(references/task-context-and-scope.md#before-you-build).") in skill
    assert skill.index("#before-you-build") < skill.index("## Begin Or Resume")
    context = _normalized("agent-skills/workchord-worker/references/task-context-and-scope.md")
    assert "Before you repair a finding, look for every other place of the same kind, and repair or report each." in context

    # A worker may write that event, and the submit evidence takes the list.
    from app.schemas.agent import TaskEventCreate
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS

    assert TaskEventCreate(event_type="agent.checkpoint", payload={"cases": ["a: b"]}).payload["cases"]
    assert "events:write" in ROLE_SCOPE_PRESETS["worker-v1"]
    fields = {name: 1 for name in ("assignment_id", "run_id", "claim_generation", "expected_task_version")}
    submit = AgentWorkSubmit(**fields, claim_id="c" * 16, summary="done", evidence={"cases": ["a: b"]})
    assert submit.evidence["cases"] == ["a: b"]
    example = _read("agent-skills/workchord-worker/references/task-context-and-scope.md")
    example = example.split("\n### Record Each Check\n")[1].split("```json\n")[1].split("```")[0]
    assert json.loads(example)["cases"] == ["<state or input>: <expected result>"]


@pytest.mark.contract
def test_reviewer_writes_an_own_list_of_cases_before_reading_the_workers() -> None:
    review = _read("agent-skills/workchord-reviewer/references/review-packet-and-verdict.md")
    probe = review.split("\n## Probe Beyond The Diff\n")[1].split("\n## ")[0]
    section = " ".join(probe.split("\n### Look for the missing case\n")[1].split("\n### ")[0].split())
    assert section.startswith(
        "Before you study the diff, the worker's tests or `cases`, write your own list from the brief")
    assert "until another pass over the code brings no new case" in section
    assert ("Take each expected result from the contract or from the criteria, not from the code, "
            "also in a check script.") in section
    assert "Then open them and try what either list lacks:" in section
    # The classes stay those of the shared section: the reviewer compares before it calls a remark optional.
    assert ("Before you call a remark optional hardening, compare it with the words of each criterion and of the "
            "contract it relies on, as in [Classify each finding](#classify-each-finding).") in section
    assert "never [optional hardening]" not in section
    assert "\n### Classify each finding\n" in review
    for part in ("missing value", "also between two reads, undone again", "or a permitted user refused",
                 "two quick actions that end unlike slow ones", "what merging records, or keeping one of several, loses",
                 "a wrong type in another system's answer that fails the rest",
                 "the exception that a list of exceptions lacks", "where the fact is not recorded",
                 "a difference from the base that no criterion asks for", "the most extreme accepted value",
                 "queries or requests that grow with the records", "look for the same fault elsewhere"):
        assert part in section, part
    probing = " ".join(probe.split())
    assert "each claim of the pull request and report as in [Review Release Notes](#review-release-notes)." in probing
    assert "Try both sides of each limit that a sentence names." in probing
    assert "\n## Review Release Notes\n" in review
    skill = _normalized("agent-skills/workchord-reviewer/SKILL.md")
    assert ("Write your own [list of cases](references/review-packet-and-verdict.md#look-for-the-missing-case) "
            "first. Then build the review packet") in skill
    text = " ".join(review.split())
    assert "say what the findings share" in text
    assert "The worker records `cases`, `checks`, `consumers`," in text


@pytest.mark.contract
def test_pm_asks_for_the_cases_and_turns_one_fault_twice_into_a_design_question() -> None:
    from app.schemas.agent import AgentTaskAssignmentCreate

    intake = _normalized("agent-skills/workchord-pm/references/intake-planning-and-task-briefs.md")
    before_dispatch = intake.split("## Check the briefs before dispatch")[1].split("## Record an Owner's Approval")[0]
    assert ("Ask the worker in the assignment's `reason` to list the states and how they are "
            "reached, differences from the base,") in before_dispatch
    assert ("extreme input and the growth of reads, with expected results, and keep the list in its evidence "
            "as `cases`.") in before_dispatch
    # The worker waits only when the assignment asks, so the PM asks in the same place.
    assert ("With many cases, have someone who will not review the result read the list before the build, and ask "
            "the worker in the `reason` to wait for that.") in before_dispatch
    assert "reason" in AgentTaskAssignmentCreate.model_fields
    assert "#check-the-briefs-before-dispatch), and ask for the worker's cases." in _normalized(
        "agent-skills/workchord-pm/SKILL.md")

    recovery = _read("agent-skills/workchord-pm/references/verification-rework-and-recovery.md")
    assert "the worker's `cases`, `risks`, `gaps` and `consumers`" in " ".join(recovery.split())
    assert "turn what you find, a missing list included, into questions." in " ".join(recovery.split())
    decide = recovery.split("\n### Decide before another round\n")[1].split("\n## ")[0]
    choices = [line.split(" | ") for line in decide.split("**Choose one.**")[1].split("\n\n")[1].splitlines()[2:]]
    decisions = [cells[1] for cells in choices]
    # The design question is one of the three decisions of the table, not a fourth one.
    assert decisions == ["**Smaller scope**", "**Another model or worker**",
                         "**A question to the owner** about the design, not another repair",
                         "**A question to the owner**"]
    # Two rows can fit one set of rejections; the design question goes first.
    assert choices[1][0].endswith("unless the next row fits")
    design = " | ".join(choices[2])
    assert design.startswith("| Each rejection finds another form of one fault in the rule itself")
    assert "Search for further forms first." in design
    assert "a design that removes the cause" in design and "beside the repair of the known forms" in design
    assert "ask as in the next row" in design

    delivery = _normalized("agent-skills/workchord-pm/references/assignment-scheduling-and-delivery-control.md")
    assert ("After a second formal rejection, [decide before another round]"
            "(verification-rework-and-recovery.md#decide-before-another-round) first.") in delivery
    # The remark arrives during the build, so the rule stands where the PM supervises it.
    supervision = delivery.split("## Supervise Delivery")[1].split("For executing work:")[0]
    assert ('A "not blocking" remark that names a gap in a criterion is not [optional hardening]'
            "(verification-rework-and-recovery.md#classify-each-finding): have the gap closed before the submission."
            ) in supervision
