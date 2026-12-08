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
