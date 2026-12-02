"""Contract coverage for MAR-SKILL-001, MAR-SKILL-002, and MAR-PKG-001."""

from __future__ import annotations

import json
import re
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
    AgentWorkSubmit,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    ModelAwareAgentWorkBegin,
)
from app.schemas.agent_routing import (
    AgentRoutingPreviewCreate,
    TaskRoutingAssessmentCommand,
)
from scripts import build_agent_skills
from app.schemas.execution_usage import ExecutionUsageWrite


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPOSITORY_ROOT / "agent-skills"
MODEL_AWARE_BODY_MODELS = {
    model.__name__: model
    for model in (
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
        if operation["id"] == "actor-roster"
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

    assert build_agent_skills.CATALOG_VERSION == "1.23.11"
    assert build_agent_skills.ROLE_METADATA["workchord-pm"]["version"] == "1.21.11"
    assert build_agent_skills.ROLE_METADATA["workchord-worker"]["version"] == "1.20.5"
    assert build_agent_skills.ROLE_METADATA["workchord-reviewer"]["version"] == "1.8.8"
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
    assert "1.23.6" in catalogs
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
