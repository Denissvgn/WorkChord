"""The codes the team-setup workflow can show are listed, so none ships untranslated."""

from __future__ import annotations

import ast
import inspect
import json
import re
import textwrap
from pathlib import Path
from typing import Any, get_args

import pytest
from fastapi.routing import APIRoute
from pydantic import BaseModel, ValidationError

import app.schemas.agent_planning as agent_planning
import app.schemas.agent_team_setup as schema
import app.services.agent_team_setup_service as service
from app.main import app
from app.routers.agent import router

CODE_LIST = Path(__file__).resolve().parents[2] / "config" / "agent-team-manifest-codes.json"
CODE_SHAPE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")
# Strings the scan meets in `.add(...)` calls that are field names, not codes shown to a person.
FIELD_NAMES = frozenset(
    {
        "actor_id",
        "actor_key",
        "plan_action_id",
        "previous_scopes",
        "privileged_scopes",
        "resulting_scopes",
        "runtime_instance_id",
        "topology_key",
    }
)


# Modules that put setup codes into validation, plan, apply and status blockers.
MODULES = (service, schema)


def _codes_in(node: ast.AST, module: object) -> set[str]:
    found: set[str] = set()
    for item in ast.walk(node):
        if isinstance(item, ast.Constant) and isinstance(item.value, str):
            value = item.value
        elif isinstance(item, ast.Name) and isinstance(getattr(module, item.id, None), str):
            value = getattr(module, item.id)
        else:
            continue
        if CODE_SHAPE.match(value):
            found.add(value)
    return found


def backend_codes() -> set[str]:
    """Codes the setup modules put in validation, plan, apply and status blockers."""

    found: set[str] = set()
    for module in MODULES:
        found |= _module_codes(module)
    return found - FIELD_NAMES


def _module_codes(module: object) -> set[str]:
    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))  # type: ignore[attr-defined]
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg in {"blocker_code", "blocker_codes", "code"}:
            found |= _codes_in(node.value, module)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add":
            for argument in node.args:
                found |= _codes_in(argument, module)
        elif isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if isinstance(key, ast.Constant) and key.value in {"blocker_code", "code"}:
                    found |= _codes_in(value, module)
    return found


def test_listed_codes_match_the_codes_the_setup_service_emits() -> None:
    listed = json.loads(CODE_LIST.read_text(encoding="utf-8"))["codes"]
    assert listed == sorted(listed)
    assert set(listed) == backend_codes(), (
        "config/agent-team-manifest-codes.json must list exactly the codes the setup modules emit; "
        "add the code there and translate it in the Team page text"
    )


# The manifest rules that carry a stable code in the 422 detail, so the setup page can word them in its language,
# and the request rules that carry one but that the page does not word yet.
SCHEMA_ERROR_CODE_LIST = Path(__file__).resolve().parents[2] / "config" / "agent-team-schema-error-codes.json"
REQUEST_ERROR_CODE_LIST = Path(__file__).resolve().parents[2] / "config" / "agent-team-request-error-codes.json"
# The modules whose rules carry a code: the setup schemas, the command headers of a setup write and the service.
RULE_MODULES = (schema, agent_planning, service)


def raised_rule_codes() -> set[str]:
    """Every code raised with ManifestRuleError. A code that is not a literal would be invisible, so it fails."""

    raised: set[str] = set()
    for module in RULE_MODULES:
        for node in ast.walk(ast.parse(Path(module.__file__).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "ManifestRuleError":
                assert node.args and isinstance(node.args[0], ast.Constant), f"line {node.lineno}: code is not a literal"
                raised.add(node.args[0].value)
    return raised


def test_every_raised_rule_code_is_listed_exactly_once() -> None:
    worded = json.loads(SCHEMA_ERROR_CODE_LIST.read_text(encoding="utf-8"))["codes"]
    pending = json.loads(REQUEST_ERROR_CODE_LIST.read_text(encoding="utf-8"))["codes"]
    raised = raised_rule_codes()

    assert worded == sorted(worded) and pending == sorted(pending)
    assert not set(worded) & set(pending)
    assert set(worded) | set(pending) == raised, (
        "Every code raised in the setup schemas is listed in config/agent-team-schema-error-codes.json (translate it "
        "in the Team page text) or in config/agent-team-request-error-codes.json, and no list keeps a code that is gone"
    )


def _duplicate_credential_detail() -> list[dict]:
    import asyncio
    import json as _json
    from copy import deepcopy

    from fastapi.exceptions import RequestValidationError
    from pydantic import ValidationError

    from app.main import redact_request_validation_input
    from app.schemas.agent_team_setup import AgentTeamMaster
    from tests.test_agent_team_setup import example_payload

    payload = deepcopy(example_payload())
    payload["workers"][0]["credential_ref"] = payload["controller"]["credential_ref"]
    try:
        AgentTeamMaster.model_validate(payload)
    except ValidationError as exc:
        response = asyncio.run(redact_request_validation_input(None, RequestValidationError(exc.errors())))  # type: ignore[arg-type]
        return _json.loads(response.body)["detail"]
    raise AssertionError("the duplicate credential_ref was accepted")


def test_the_duplicate_credential_reference_response_keeps_its_stable_code_beside_the_english_message() -> None:
    (item,) = _duplicate_credential_detail()
    assert item["code"] == "team_values_not_unique"
    assert item["params"] == {"field": "credential_ref"}
    # Existing clients read type, loc and msg as before.
    assert item["type"] == "value_error"
    assert item["msg"] == "Value error, Agent-team credential_ref values must be unique"


# ---------------------------------------------------------------------------------------------------------------------
# A rule or refusal added later must name itself: the source is scanned for every raise, and every value of every
# request is broken to find a refusal that no scan of this source can see.

SETUP_PATH = "/agent/team-setup/"
CODED_REFUSALS = {
    "ManifestRuleError", "AgentTeamSetupConflictError", "AgentTeamSetupPermissionError", "AuthorityError",
    "_topology_identity_mismatch",  # builds an AgentTeamSetupConflictError
}
# (where, what is raised): why no team setup request needs a code of its own here.
UNCODED_RAISES = {
    ("parse_agent_team_master", "ValueError"): "Unreachable: every request model has validated its manifest.",
    ("parse_agent_team_master", "UnsupportedAgentTeamMasterVersion"):
        "Unreachable: schema_version is a literal of the request model.",
    ("AgentTeamSetupReportCounts.validate_member_counts", "ValueError"): "A response the server builds.",
    ("AgentTeamDispatchAvailability.validate_unknown_availability", "ValueError"): "A response the server builds.",
    ("AgentTeamSetupReport.validate_bounded_secret_free_report", "ValueError"): "A response the server builds.",
    ("AgentTeamSetupService._require_operator", "AgentPermissionError"): "Authentication: the bootstrap identity.",
    ("AgentTeamSetupService._connection_manifest", "ValueError"): "Caught there and reported with a code.",
    ("AgentTeamSetupService._stage_event", "ValueError"):
        "An internal bound on events the server builds from bounded values.",
    ("AgentTeamSetupService._apply_create_or_update", "CredentialDeliveryError"): "Reported as a coded receipt.",
    ("AgentTeamSetupService._apply_identity_replacement", "CredentialDeliveryError"): "Reported as a coded receipt.",
    ("AgentTeamSetupService._apply_replace_recovery", "CredentialDeliveryError"): "Reported as a coded receipt.",
    ("AgentTeamSetupService._select_status_topology", "AgentTeamCallerUnboundError"):
        "Authorization of a read; the status read answers it with a blocker code.",
    ("AgentTeamSetupService._select_status_topology", "AgentPermissionError"): "Authorization of a read.",
    ("AgentTeamSetupService.rename_team", "NotFoundError"): "A lookup that answers 404.",
    ("AgentTeamSetupService._observe_waiting_removal", "NotFoundError"): "A lookup that answers 404.",
    ("AgentTeamSetupService.preview_waiting_removal", "NotFoundError"): "A lookup that answers 404.",
    ("AgentTeamSetupService.remove_waiting_member", "NotFoundError"): "A lookup that answers 404.",
    ("AgentTeamSetupService.preview_removal", "NotFoundError"): "A lookup that answers 404.",
    ("AgentTeamSetupService.acknowledge_runtime", "RuntimeError"): "An internal ordering invariant.",
    ("AgentTeamSetupService.acknowledge_runtime", "AgentPermissionError"): "Authentication of the onboarding key.",
    ("AgentTeamSetupService._acknowledge_runtime_locked", "AgentPermissionError"):
        "Authentication of the onboarding key.",
    ("preview_agent_team_removal", "HTTPException"): "A lookup that answers 404.",
    ("acknowledge_agent_team_runtime", "HTTPException"): "Authentication: no onboarding key.",
}


def _raises(node: ast.AST, owner: str = ""):
    """(enclosing class and function, raised name) for every raise that names an exception."""

    for child in ast.iter_child_nodes(node):
        inner = owner
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            inner = f"{owner}.{child.name}" if owner else child.name
        elif isinstance(child, ast.Raise) and child.exc is not None:
            raised = child.exc.value if isinstance(child.exc, ast.Await) else child.exc
            raised = raised.func if isinstance(raised, ast.Call) else raised
            yield owner, getattr(raised, "id", getattr(raised, "attr", None))
        yield from _raises(child, inner)


def _source_tree(subject: object) -> ast.Module:
    return ast.parse(textwrap.dedent(inspect.getsource(subject)))


def _setup_routes() -> list[APIRoute]:
    return [route for route in router.routes if isinstance(route, APIRoute) and route.path.startswith(SETUP_PATH)]


def test_every_refusal_of_a_setup_request_names_its_rule() -> None:
    trees = [_source_tree(subject) for subject in (schema, agent_planning.AgentPlanningCommandContext, service)]
    trees += [_source_tree(route.endpoint) for route in _setup_routes()]
    uncoded = {(owner, name) for tree in trees for owner, name in _raises(tree) if name not in CODED_REFUSALS}

    assert uncoded - set(UNCODED_RAISES) == set(), (
        "Raise ManifestRuleError for a request rule, or AgentTeamSetupConflictError or AgentTeamSetupPermissionError "
        "for a refusal, so a client reads a code and not an English sentence"
    )
    assert set(UNCODED_RAISES) - uncoded == set(), "an exception listed here is no longer raised"


def test_the_shared_contract_checks_are_reached_only_through_the_coding_wrapper() -> None:
    callers = {
        node.name
        for node in ast.walk(_source_tree(schema)) if isinstance(node, ast.FunctionDef)
        for call in ast.walk(node)
        if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "ensure_secret_free"
    }

    assert callers == {"_ensure_secret_free"}


def _member(key: str, role: str, scope: str, mode: str, package: str) -> dict[str, Any]:
    return {
        "actor_key": key, "actor_name": key, "display_name": key, "role": role, "scope_preset": scope,
        "profile_key": "a-profile", "skill_package": {"name": package, "version": "1.0.0", "sha256": "0" * 64},
        "assignment_modes": [mode], "model_binding_keys": ["a-model"], "default_model_binding_key": "a-model",
        "runtime_ref": f"runtime://{key}", "credential_ref": f"sink/{key}",
        "declared_tool_tags": {"a-model": ["a-tool"]},
    }


def _valid_requests() -> dict[str, dict[str, Any]]:
    """One accepted body of each team setup request model, with every field present."""

    pm = _member("first-pm", "pm", "pm-v1", "ownership", "workchord-pm")
    manifest = {
        "schema_version": "agent-team-master-v2", "topology_key": "a-team", "server_url": "http://server",
        "credential_sink_ref": "sink", "required_server_features": ["a-feature"], "controller": pm,
        "additional_pms": [_member("second-pm", "pm", "pm-v1", "ownership", "workchord-pm")],
        "workers": [_member("worker", "worker", "worker-v1", "execution", "workchord-worker")],
        "verifiers": [_member("verifier", "verifier", "verifier-v1", "verification", "workchord-reviewer")],
        "readiness_policy": {
            "minimum_execution_workers": 1, "require_independent_verifier_when_assessed": True,
            "maximum_runtime_staleness_seconds": 300,
        },
    }
    reviewed = {"manifest": manifest, "expected_topology_revision": 0, "review_team_settings": True}
    connection = {
        "topology_key": "a-team", "expected_topology_revision": 0, "member": pm, "existing_actor_id": 1,
        "additional_pm": True, "team_display_name": "A team",
    }
    return {
        "AgentTeamManifestRequest": {"manifest": manifest},
        "AgentTeamPlanRequest": {**reviewed, "expected_topology_key": "a-team"},
        "AgentTeamApplyRequest": {
            **reviewed, "plan_digest": "0" * 64, "approved_action_ids": ["create-worker"],
            "confirmed_action_ids": ["create-worker"],
        },
        "AgentTeamConnectPlanRequest": connection,
        "AgentTeamConnectApplyRequest": {**connection, "plan_digest": "0" * 64, "confirmed_action_id": "create-pm"},
        "AgentTeamRename": {"display_name": "A team", "expected_name_revision": 1},
        "AgentTeamRemovalConfirmation": {"revision": "0" * 64},
        "AgentTeamRuntimeIdentityChangeAcknowledgement": {
            "topology_key": "a-team", "previous_instance_id": "one", "acknowledged_instance_id": "two",
        },
        "AgentTeamRuntimeAcknowledgement": {
            "schema_version": "agent-team-runtime-ack-v1", "expected_previous_acknowledgement_digest": "0" * 64,
            "topology_key": "a-team", "topology_revision": 1, "actor_key": "worker", "role": "worker",
            "skill_package": pm["skill_package"], "profile_revision": "one",
            "model_binding_revisions": {"a-model": 1}, "server_features": ["a-feature"],
            "supported_assignment_modes": ["execution"], "runtime_instance_id": "one",
        },
        "AgentPlanningCommandContext": {"idempotency_key": "one", "rationale": "one", "correlation_id": "one"},
        "PMProjectOwnerUpdate": {"actor_key": "first-pm", "expected_revision": 0, "expected_topology_revision": 1},
        "PMPrimaryTransfer": {"actor_key": "first-pm", "expected_topology_revision": 1},
    }


def _request_models() -> list[type[BaseModel]]:
    models = {
        parameter.field_info.annotation
        for route in _setup_routes() for parameter in route.dependant.body_params
    }
    # The command headers of a setup write are validated as one model of their own.
    return sorted(models | {agent_planning.AgentPlanningCommandContext}, key=lambda model: model.__name__)


def _absent_fields(model: type[BaseModel], body: dict[str, Any], path: str) -> list[str]:
    """Fields of a model, and of the models it nests, that the body does not set and so would not be broken."""

    absent: list[str] = []
    for name, field in model.model_fields.items():
        if name not in body:
            absent.append(path + name)
            continue
        nested = [field.annotation, *get_args(field.annotation)]
        inner = next((item for item in nested if isinstance(item, type) and issubclass(item, BaseModel)), None)
        if inner is not None:
            for value in body[name] if isinstance(body[name], list) else [body[name]]:
                absent += _absent_fields(inner, value, f"{path}{name}.")
    return absent


_HOSTILE: tuple[Any, ...] = (
    None, True, -1, 0, 10**30, 1.5, "", "  ", "x" * 2_001, "\u00e9" * 1_100, "two\nlines", " padded ",
    "http://[unclosed", "https://user:word@host", "sink?token=1", "bearer abcdefghijklmnop", "Not Stable",
    "1" * 1_048_577 + ".0.0", [], [""], ["a", "a"], {}, {"": 1}, {"token": ["a"]}, {"private_key_pem": ["a"]},
)
_HOSTILE_KEYS = ("", "Not Stable", "token", "private_key_pem")


def _broken(value: Any):
    """Every copy of ``value`` with one node replaced, removed, added or renamed."""

    yield from _HOSTILE
    if isinstance(value, dict):
        yield {**value, "unknown_field": 1}
        for key, item in value.items():
            yield {other: kept for other, kept in value.items() if other != key}
            for name in _HOSTILE_KEYS:
                yield {name if other == key else other: kept for other, kept in value.items()}
            for changed in _broken(item):
                yield {**value, key: changed}
    elif isinstance(value, list) and value:
        yield [*value, value[0]]
        for index, item in enumerate(value):
            for changed in _broken(item):
                yield [*value[:index], changed, *value[index + 1:]]


def test_the_request_bodies_cover_every_setup_route_and_field() -> None:
    models = _request_models()
    bodies = _valid_requests()
    paths = {"/api" + route.path for route in _setup_routes()}

    assert {path for path in app.openapi()["paths"] if "team-setup" in path} == paths, "a route outside this scan"
    assert {model.__name__ for model in models} == set(bodies), "give each request model one valid body"
    for model in models:
        model.model_validate(bodies[model.__name__])
        assert _absent_fields(model, bodies[model.__name__], "") == [], model.__name__


@pytest.mark.parametrize("model", _request_models(), ids=lambda model: model.__name__)
def test_no_broken_value_is_refused_without_a_code_or_a_schema_type(model: type[BaseModel]) -> None:
    """A new validator that raises a plain error, or fails with another exception, shows up here by itself."""

    uncoded: set[tuple[tuple[Any, ...], str]] = set()
    for body in _broken(_valid_requests()[model.__name__]):
        try:
            model.model_validate(body)
        except ValidationError as refusal:
            uncoded |= {
                (error["loc"], error["msg"][:200]) for error in refusal.errors()
                if error["type"] in {"value_error", "assertion_error"}
                and not getattr(error["ctx"]["error"], "code", None)
            }

    assert uncoded == set()
