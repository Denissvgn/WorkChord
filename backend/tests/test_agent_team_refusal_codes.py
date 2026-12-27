"""Every code a Team page request can be refused with is listed, so none ships without words on the page."""

from __future__ import annotations

import ast
import importlib
import json
import re
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"
CONFIG = Path(__file__).resolve().parents[2] / "config"
CODE_SHAPE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")

# The modules whose refusals a team setup request can answer with.
MODULES = (
    "services.agent_team_setup_service",
    "services.pm_ownership_service",
    "services.quota_coverage",
    "routers.agent",
    "authority",
    "http_authority",
    "maintenance",
    "query_limits",
    "main",
    "utils.agent_rationale",
)
CODED_REFUSALS = {"AgentTeamSetupConflictError", "AgentTeamSetupPermissionError", "AuthorityError",
                  "PlanningConflict", "_refuse"}
# (module, function, expression) of a refusal whose code is not written where it is raised: where its codes come from.
# "literals" reads the codes assigned to that name in the function; "quota" is what a coverage decision names.
COMPUTED = {
    ("services.agent_team_setup_service", "_registered_actor", "coverage.reason"): "quota",
    ("services.quota_coverage", "require_coverage", "decision.reason"): "quota",
    ("services.quota_coverage", "_refuse", "reason"): "the calls of _refuse, read themselves",
    ("services.agent_team_setup_service", "_plan_connection", "exc.code"): "a refusal raised elsewhere",
    ("services.agent_team_setup_service", "apply_connection", "exc.code"): "a refusal raised elsewhere",
    # The other source of this name is the compatibility blockers: config/agent-team-manifest-codes.json.
    ("services.agent_team_setup_service", "_plan_connection", "code"): "literals",
    ("http_authority", "resolve_http_identity", "code"): "literals",
}
# Codes these modules raise that no request of the Team page can answer with, so the page needs no words for them.
NOT_A_TEAM_PAGE_REQUEST = {
    "agent_team_ack_assignment_mode_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_contract_outdated": "the runtime's onboarding acknowledgement",
    "agent_team_ack_credential_state_invalid": "the runtime's onboarding acknowledgement",
    "agent_team_ack_feature_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_identity_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_package_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_rate_limited": "the runtime's onboarding acknowledgement",
    "agent_team_ack_replay_conflict": "the runtime's onboarding acknowledgement",
    "agent_team_ack_revision_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_runtime_instance_mismatch": "the runtime's onboarding acknowledgement",
    "agent_team_ack_runtime_instance_missing": "the runtime's onboarding acknowledgement",
    "pm_harness_session_required": "the runtime's onboarding acknowledgement; as a blocker it has words",
    "agent_team_actor_outside_topology": "task dispatch",
    "pm_project_owner_required": "a PM agent's project writes",
    "agent_key_required": "routes that only an agent key opens",
    "agent_scope_required": "agent task routes",
    "accountable_review_required": "task review",
    "independent_review_required": "task review",
    "owner_acceptance_required": "task review",
    "availability_command_required": "availability writes",
    "comment_authorship_required": "comment writes",
    "time_entry_author_required": "time entry writes",
    "usage_command_required": "usage writes",
    "unscoped_query_denied": "a server error in a project-scoped query",
    "unscoped_write_denied": "a server error in a project-scoped write",
    "unclassified_route": "a server error for a route without a policy",
    "resource_unavailable": "task routes",
    "command_reason_malformed": "a header the team requests do not send",
    "invalid_revision_context": "a header the team requests do not send",
}


def _quota_reasons(tree: ast.AST) -> set[str]:
    """The reasons a coverage decision gives: every code assigned to `reason` or passed as the reason of a Coverage."""

    found: set[str] = set()
    for node in ast.walk(tree):
        value = None
        if isinstance(node, ast.Assign) and any(getattr(target, "id", "") == "reason" for target in node.targets):
            value = node.value
        elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Coverage" and len(node.args) > 2:
            value = node.args[2]
        if value is not None:
            found |= {item.value for item in ast.walk(value)
                      if isinstance(item, ast.Constant) and isinstance(item.value, str) and CODE_SHAPE.match(item.value)}
    return found


def _raised_codes() -> set[str]:
    codes: set[str] = set()
    computed: set[tuple[str, str, str]] = set()
    quota = ast.parse((APP / "services" / "quota_coverage.py").read_text(encoding="utf-8"))
    for name in MODULES:
        tree = ast.parse((APP / f"{name.replace('.', '/')}.py").read_text(encoding="utf-8"))
        functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for node in ast.walk(tree):
            # An error envelope written out as a dict.
            if isinstance(node, ast.Dict):
                codes |= {value.value for key, value in zip(node.keys, node.values)
                          if isinstance(key, ast.Constant) and key.value == "code"
                          and isinstance(value, ast.Constant) and CODE_SHAPE.match(str(value.value))}
            # The code an envelope falls back to when the error has none of its own.
            if (isinstance(node, ast.Call) and getattr(node.func, "id", "") == "getattr" and len(node.args) == 3
                    and getattr(node.args[1], "value", None) == "code"):
                codes.add(node.args[2].value)
                continue
            if not (isinstance(node, ast.Call)
                    and getattr(node.func, "id", getattr(node.func, "attr", "")) in CODED_REFUSALS):
                continue
            if not node.args:
                codes.add("permission_denied")  # AuthorityError's own default
                continue
            argument = node.args[0]
            if isinstance(argument, ast.Constant):
                codes.add(argument.value)
                continue
            if isinstance(argument, ast.Name) and argument.id.isupper():
                codes.add(getattr(importlib.import_module(f"app.{name}"), argument.id))
                continue
            enclosing = [function for function in functions if function.lineno <= node.lineno <= function.end_lineno]
            function = max(enclosing, key=lambda item: item.lineno)
            where = (name, function.name, ast.unparse(argument))
            assert where in COMPUTED, f"line {node.lineno}: say where the codes of this refusal come from: {where}"
            computed.add(where)
            if COMPUTED[where] == "quota":
                codes |= _quota_reasons(quota)
            elif COMPUTED[where] == "literals":
                codes |= {
                    item.value
                    for assignment in ast.walk(function)
                    if isinstance(assignment, ast.Assign)
                    and any(getattr(target, "id", "") == ast.unparse(argument) for target in assignment.targets)
                    for item in ast.walk(assignment.value)
                    if isinstance(item, ast.Constant) and isinstance(item.value, str) and CODE_SHAPE.match(item.value)
                }
    assert computed == set(COMPUTED), f"these computed refusals are gone: {set(COMPUTED) - computed}"
    return codes


def test_every_refusal_of_a_team_request_is_listed_for_the_page_to_word() -> None:
    listed = json.loads((CONFIG / "agent-team-refusal-codes.json").read_text(encoding="utf-8"))["codes"]
    raised = _raised_codes()

    assert listed == sorted(set(listed))
    assert set(NOT_A_TEAM_PAGE_REQUEST) <= raised, "an excluded code is no longer raised"
    assert set(listed) == raised - set(NOT_A_TEAM_PAGE_REQUEST), (
        "config/agent-team-refusal-codes.json lists the codes a Team page request can be refused with: add a new one "
        "there and give it words in the Team page text, or name why the page cannot receive it"
    )
