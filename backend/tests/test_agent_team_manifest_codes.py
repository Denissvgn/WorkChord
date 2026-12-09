"""The codes the team-setup workflow can show are listed, so none ships untranslated."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import app.schemas.agent_team_setup as schema
import app.services.agent_team_setup_service as service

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


# The manifest rules that carry a stable code in the 422 detail, so the setup page can word them in its language.
SCHEMA_ERROR_CODE_LIST = Path(__file__).resolve().parents[2] / "config" / "agent-team-schema-error-codes.json"


def test_listed_schema_error_codes_match_the_rules_the_manifest_schema_raises() -> None:
    listed = json.loads(SCHEMA_ERROR_CODE_LIST.read_text(encoding="utf-8"))["codes"]
    tree = ast.parse(Path(schema.__file__).read_text(encoding="utf-8"))
    raised = {
        node.args[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and getattr(node.func, "id", "") == "ManifestRuleError"
        and node.args
        and isinstance(node.args[0], ast.Constant)
    }
    assert listed == sorted(listed)
    assert set(listed) == raised, (
        "config/agent-team-schema-error-codes.json must list exactly the codes the manifest schema raises; "
        "add the code there and translate it in the Team page text"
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
