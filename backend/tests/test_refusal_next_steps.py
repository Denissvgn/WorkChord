"""Every verification and review refusal names the legal next step, over REST, MCP and the task page."""

import ast
import json
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from app import refusal_next_steps as catalogue
from app.authority import Authority, AuthorityError
from app.commands import PlanningConflict
from app.main import app
from app.mcp_server import _structured_tool_error, mcp
from app.project_access import project_access_notice
from app.refusal_next_steps import NEXT_STEPS, NOT_REFUSAL_CODES, next_step_for
from app.routers.agent import get_assignment_reader, get_topology_reader
from app.services.agent_routing_rollout import AgentRoutingRolloutService
from app.services.agent_routing_service import AgentRoutingConflictError, AgentRoutingService
from app.services.agent_team_setup_service import AgentTeamSetupConflictError
from app.services.delivery_merge_gate import MERGE_READS, MERGE_REMEDIES
from app.services.github_reconciliation_service import NEXT_ACTION_CODES
from app.services.github_status_service import GITHUB_CHECK_STATES, GITHUB_ERROR_CODES

APP_DIR = Path(__file__).resolve().parents[1] / "app"
CATALOGUE = APP_DIR / "refusal_next_steps.py"
CATALOGUE_CALLS = {"with_next_step", "next_step_for"}

# Coded refusals in the review and verification code that deliberately have no next step.
# Each group says why; the message the refusal carries already tells the caller what to do.
NO_NEXT_STEP = {
    # The request came through the wrong channel or identity; the message names the right one.
    "agent_protocol_required": "an agent uses its assigned work commands, which the message names",
    "attributable_reviewer_required": "the caller must act as an attributable person or operator, not a shared key",
    # The agent work-package protocol reports these and its own verification is the remedy.
    "package_verification_required": "the work package must pass its own verification protocol first",
    "package_context_stale": "the work package must be verified again against the current task revision",
    # The merge hold builds its own next step, because the step depends on what the pull request shows.
    "delivery_merge_pending": "the refusal carries the next step of its own merge hold",
    # Nothing is left to do, or the work itself must change first.
    "acceptance_already_recorded": "the acceptance already stands; there is nothing to record",
    "task_postponed": "postponed work is reactivated through planning before it can be verified",
    "execution_output_conflict": "the worker's own recorded output contradicts itself and only the worker can correct it",
}


def _name(node):
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


def _calls_catalogue(node):
    return any(isinstance(item, ast.Call) and _name(item.func) in CATALOGUE_CALLS for item in ast.walk(node))


def app_modules():
    """Every application module except migrations and the catalogue itself, parsed once."""
    return {path: ast.parse(path.read_text(encoding="utf-8")) for path in sorted(APP_DIR.rglob("*.py"))
            if "migrations" not in path.parts and path != CATALOGUE}


def refusal_codes_in(modules):
    """The codes the review and verification code refuses with, by walking the syntax trees.

    A refusal is a call to ``ReviewRefused`` (or a subclass) or to a module-level helper whose first
    parameter is ``code`` and that looks the code up in the catalogue. The modules that make such calls
    are the review and verification code; in them, a call to any exception type whose ``detail`` serves
    the catalogue, a ``code=`` keyword and a ``{"code": ...}`` literal count too. A code given as a
    module or class constant is resolved to its value.
    """
    constants, bases, served = defaultdict(set), {}, {"ReviewRefused"}
    helpers = {}
    for path, tree in modules.items():
        helpers[path] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        constants[target.id].add(node.value.value)
            elif isinstance(node, ast.ClassDef):
                bases[node.name] = {_name(base) for base in node.bases}
                if any(isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "detail"
                       and _calls_catalogue(item) for item in node.body):
                    served.add(node.name)
        for node in tree.body:
            if (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.args.args
                    and node.args.args[0].arg == "code" and _calls_catalogue(node)):
                helpers[path].add(node.name)
    review_types = {"ReviewRefused"}
    while True:
        grown = {name for name, parents in bases.items() if parents & review_types} - review_types
        grown_served = {name for name, parents in bases.items() if parents & served} - served
        if not grown and not grown_served:
            break
        review_types |= grown
        served |= grown_served
    shared_helpers = set().union(*helpers.values())

    def text(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        name = _name(node)
        values = constants.get(name, set()) if name else set()
        return next(iter(values)) if len(values) == 1 else None

    def code_of(call):
        keyword = next((item.value for item in call.keywords if item.arg == "code"), None)
        return text(keyword) if keyword is not None else text(call.args[0]) if call.args else None

    def refuses(path, call):
        name = _name(call.func)
        local = {node.name for node in modules[path].body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        return name in review_types or name in helpers[path] or (name in shared_helpers and name not in local)

    codes = defaultdict(set)
    for path, tree in modules.items():
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        review_code = any(refuses(path, call) for call in calls)
        where = path.relative_to(APP_DIR).as_posix()
        for call in calls:
            if refuses(path, call) or review_code and _name(call.func) in served:
                if code := code_of(call):
                    codes[code].add(where)
            elif review_code:
                for keyword in call.keywords:
                    if keyword.arg == "code" and (code := text(keyword.value)):
                        codes[code].add(where)
        if review_code:
            for node in ast.walk(tree):
                if isinstance(node, ast.Dict):
                    for key, value in zip(node.keys, node.values):
                        if isinstance(key, ast.Constant) and key.value == "code" and (code := text(value)):
                            codes[code].add(where)
    return codes


def source_strings(modules):
    """Every string constant in the application, wherever a code is raised, returned or compared."""
    return {node.value for tree in modules.values() for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)}


def test_every_review_refusal_code_in_the_source_has_a_next_step_or_a_reason():
    codes = refusal_codes_in(app_modules())
    # The walk still reaches each kind of refusal this guard exists for.
    assert {"review_requires_resolved_leaf", "independent_review_required", "verification_publisher_unverifiable",
            "verification_evidence_unavailable"} <= codes.keys(), "the walk no longer finds the review refusals"
    missing = sorted(f"{code} ({', '.join(sorted(where))})" for code, where in codes.items()
                     if code not in NEXT_STEPS and code not in NO_NEXT_STEP and code not in NOT_REFUSAL_CODES)
    assert not missing, ("These refusal codes have no next step in app/refusal_next_steps.py; add one, or add the "
                         f"code to NO_NEXT_STEP in this file with the reason it needs none: {missing}")


def test_every_exemption_names_a_code_that_is_still_refused():
    codes = refusal_codes_in(app_modules())
    assert all(reason.strip() for reason in NO_NEXT_STEP.values())
    stale = sorted(set(NO_NEXT_STEP) - codes.keys())
    assert not stale, f"Remove exemptions for codes the review code no longer refuses with: {stale}"
    assert not set(NO_NEXT_STEP) & set(NEXT_STEPS), "a code with a next step needs no exemption"


def test_the_catalogue_names_no_code_the_source_no_longer_raises():
    stale = sorted(set(NEXT_STEPS) - source_strings(app_modules()))
    assert not stale, f"Remove next steps for codes nothing raises: {stale}"


REFUSAL_FORMS = """
from app.refusal_next_steps import ReviewRefused, next_step_for

NEW_CONSTANT = "refused_through_a_constant"


class Codes:
    CLASS_CONSTANT = "refused_through_a_class_constant"


class NarrowerRefusal(ReviewRefused):
    pass


def _refuse(code, message):
    raise SomeConflict(code, message, next_step=next_step_for(code))


def review(task):
    raise ReviewRefused("refused_positionally", "Refused.")
    raise ReviewRefused(code="refused_by_keyword", message="Refused.", task_id=task.id)
    raise ReviewRefused(NEW_CONSTANT, "Refused.")
    raise ReviewRefused(Codes.CLASS_CONSTANT, "Refused.")
    raise NarrowerRefusal("refused_by_a_subclass", "Refused.")
    _refuse("refused_through_a_helper", "Refused.")
    return {"code": "refused_in_a_literal", "message": "Refused."}
"""


def test_the_walk_reads_every_form_a_refusal_is_written_in():
    path = APP_DIR / "services" / "refusal_forms.py"
    codes = refusal_codes_in({path: ast.parse(REFUSAL_FORMS)})
    assert set(codes) == {
        "refused_positionally", "refused_by_keyword", "refused_through_a_constant", "refused_through_a_class_constant",
        "refused_by_a_subclass", "refused_through_a_helper", "refused_in_a_literal",
    }
    unrelated = refusal_codes_in({path: ast.parse('def read():\n    return {"code": "not_a_refusal"}\n')})
    assert not unrelated, "code outside the review and verification code is not collected"


def _check_catalogue_keys(source: str):
    """Catch repeated keys before dict construction discards an earlier definition."""
    for node in ast.parse(source).body:
        if not isinstance(node, (ast.AnnAssign, ast.Assign)) or not isinstance(node.value, ast.Dict):
            continue
        target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0]
        if not isinstance(target, ast.Name) or target.id not in {"NEXT_STEPS", "VARIANTS"}:
            continue
        seen = {}
        for key, value in zip(node.value.keys, node.value.values, strict=True):
            assert isinstance(key, ast.Constant) and isinstance(key.value, str), "Use literal refusal keys"
            kind = ast.unparse(value.args[0]) if isinstance(value, ast.Call) and value.args else ast.unparse(value)
            location = f"{target.id}[{key.value!r}] at line {key.lineno} (kind {kind})"
            if key.value in seen:
                raise ValueError(f"Duplicate refusal definitions at {seen[key.value]} and {location}")
            seen[key.value] = location


def test_catalogue_definitions_cannot_be_shadowed():
    _check_catalogue_keys(CATALOGUE.read_text(encoding="utf-8"))
    example = """VARIANTS = {
    'role': _step('ask_for_project_role', 'owner', 'Ask an owner.'),
    'role': _step('ask_for_project_role', 'manager', 'Ask a manager.'),
}"""
    with pytest.raises(ValueError) as error:
        _check_catalogue_keys(example)
    assert "ask_for_project_role" in str(error.value)
    for line in (2, 3):
        assert f"VARIANTS['role'] at line {line}" in str(error.value)


def route_templates():
    return {f"{method.upper()} {path}" for path, item in app.openapi()["paths"].items() for method in item}


async def mcp_tool_names():
    return {tool.name for tool in await mcp.list_tools()}


async def test_every_next_step_is_a_sentence_with_commands_that_exist():
    routes, tools = route_templates(), await mcp_tool_names()
    for kind, step in catalogue.KINDS.items():
        assert set(step) == {"kind", "authority", "message", "commands", "ui_action"}, kind
        assert kind and step["authority"], kind
        assert step["message"].endswith(".") and len(step["message"].split()) >= 8, kind
        assert step["ui_action"] in {None, catalogue.UI_ACTION_RECORD_PROVENANCE, catalogue.UI_ACTION_ACCEPT_AS_OWNER}, kind
        for channel, command in step["commands"].items():
            if channel == "mcp":
                assert command in tools, (kind, command)
            else:
                assert channel in {"rest", "agent_rest", "workspace_rest"}, (kind, channel)
                assert command in routes, (kind, command)


@pytest.mark.parametrize(("field", "incompatible"), [
    ("authority", "workspace_owner"),
    ("message", "Ask for a workspace role."),
    ("commands", {"rest": "PUT /api/auth/workspace-members/{principal_id}"}),
    ("ui_action", "accept_as_owner"),
])
def test_a_conflicting_kind_reports_both_definition_locations(field, incompatible):
    original = NEXT_STEPS["no_project_membership"]
    conflicting = {**original, field: incompatible}
    with pytest.raises(ValueError) as error:
        catalogue._index_kinds({"project_notice": original}, {"role_variant": conflicting})
    detail = str(error.value)
    assert f"{original['kind']!r} has conflicting definitions" in detail
    assert "NEXT_STEPS['project_notice']" in detail
    assert "VARIANTS['role_variant']" in detail
    assert f"({field})" in detail


PROJECT_ROLE_ROUTE = "PUT /api/auth/project-members/{project_id}/{principal_id}"
WORKSPACE_ROLE_ROUTE = "PUT /api/auth/workspace-members/{principal_id}"


def test_agent_without_project_membership_gets_the_project_role_remedy():
    notice = project_access_notice(Authority(17, "agent"))
    step = notice["next_step"]
    assert (step["kind"], step["authority"]) == ("ask_for_project_role", "workspace_owner_operator_or_project_manager")
    assert "the agent's principal a project role with a written reason" in step["message"]
    assert step["commands"] == {"rest": PROJECT_ROLE_ROUTE}
    mcp_error = json.loads(_structured_tool_error(AuthorityError(), access_notice=notice))
    assert mcp_error["access_notice"]["next_step"] == step


@pytest.mark.parametrize(("reader", "kind", "commands", "instruction"), [
    (get_topology_reader, "ask_for_workspace_role", {"rest": WORKSPACE_ROLE_ROUTE},
     "Ask a workspace owner to give you a workspace role"),
    (get_assignment_reader, "ask_for_project_or_workspace_role",
     {"rest": PROJECT_ROLE_ROUTE, "workspace_rest": WORKSPACE_ROLE_ROUTE},
     "for a role in that project. You can also ask a workspace owner for a workspace role."),
])
async def test_person_without_read_access_gets_the_remedy_for_that_read(reader, kind, commands, instruction):
    service = SimpleNamespace(db=SimpleNamespace(info={"authority": Authority(17, "human")}))
    with pytest.raises(AuthorityError) as refused:
        await reader(service, None)
    assert refused.value.status == 403
    detail = refused.value.detail()
    assert detail["code"] == "workspace_role_required"
    step = detail["next_step"]
    authority = "workspace_owner" if reader is get_topology_reader else "workspace_owner_operator_or_project_manager"
    assert (step["kind"], step["authority"]) == (kind, authority)
    assert instruction in step["message"]
    assert step["commands"] == commands


def test_the_provenance_record_is_offered_only_where_the_refusal_names_that_remedy():
    source = (APP_DIR / "services" / "review_provenance.py").read_text(encoding="utf-8")
    assert source.count('step="record_provenance"') == source.count("remedy=remedy(") >= 2
    # No default step sends a verification refusal to a record that work with runs would be refused.
    for code in ("verification_publisher_unverifiable", "verification_candidate_unverifiable",
                 "verification_independence_unverifiable", "verification_contributors_unverifiable"):
        assert NEXT_STEPS[code]["ui_action"] is None
        assert "manual-provenance" not in " ".join(NEXT_STEPS[code]["commands"].values())


async def test_a_disabled_deployment_switch_is_the_deployment_operators_step_not_team_readiness():
    off = AgentRoutingRolloutService(settings_override=SimpleNamespace(model_aware_routing_mode="off"))
    with pytest.raises(AgentRoutingConflictError) as refused:
        await AgentRoutingService(None, rollout_service=off)._require_preview_rollout(None)
    step = refused.value.detail()["next_step"]
    assert (step["kind"], step["authority"]) == ("enable_routing_mode", "deployment_operator")
    assert "MODEL_AWARE_ROUTING_MODE" in step["message"]

    waiting = AgentRoutingRolloutService(settings_override=SimpleNamespace(model_aware_routing_mode="shadow"))
    with pytest.raises(AgentRoutingConflictError) as not_ready:
        await AgentRoutingService(None, rollout_service=waiting)._require_preview_rollout(None)
    assert not_ready.value.detail()["next_step"]["kind"] == "ready_routing_topology"


def test_the_task_id_fills_the_command_templates_without_changing_the_catalogue():
    step = next_step_for("verification_candidate_unverifiable", task_id=42, variant="record_provenance")
    assert step["commands"]["rest"] == "POST /api/tasks/42/manual-provenance"
    assert catalogue.VARIANTS["record_provenance"]["commands"]["rest"].endswith("{task_id}/manual-provenance")
    assert next_step_for("not_a_refusal") is None


@pytest.mark.parametrize(("code", "authority", "commands"), [
    ("rework_worker_outside_topology", "project_manager_or_pm_agent",
     {"rest": "GET /api/agent/team-setup/status", "mcp": "agent_get_team_setup_status"}),
    ("verification_criterion_stale", "assigned_agent_verifier",
     {"rest": "GET /api/agent/me/reviews", "mcp": "agent_get_my_reviews"}),
])
def test_rework_guidance_names_the_responsible_role_and_readback(code, authority, commands):
    step = next_step_for(code)
    assert step["authority"] == authority
    assert step["commands"] == commands


@pytest.mark.parametrize("code", sorted(NEXT_STEPS))
def test_each_envelope_carries_the_same_next_step_over_rest_and_mcp(code):
    expected = next_step_for(code)
    for error in (AuthorityError(code, "Refused."), PlanningConflict(code, "Refused."),
                  AgentRoutingConflictError(code, "Refused.", target_actor_id=3),
                  AgentTeamSetupConflictError(code, "Refused.", target_actor_id=3)):
        assert error.detail()["next_step"] == expected
        # The MCP tool error is the same envelope the REST handler returns.
        assert json.loads(_structured_tool_error(error)) == error.detail()


def test_a_code_without_an_entry_and_an_explicit_next_step_are_left_alone():
    assert "next_step" not in AuthorityError("permission_denied").detail()
    own = {"kind": "custom"}
    assert AgentRoutingConflictError("verification_candidate_unverifiable", "Refused.", next_step=own).detail()["next_step"] == own


def test_the_rollout_refusal_keeps_its_readiness_detail_and_gains_the_next_step():
    status = AgentRoutingRolloutService().status()
    error = AgentRoutingConflictError("model_aware_routing_preview_unavailable", "Unavailable.",
                                      effective_mode=status.effective_mode.value, blocker_codes=list(status.blocker_codes))
    detail = error.detail()
    assert detail["effective_mode"] == "off" and detail["next_step"]["kind"] == "ready_routing_topology"


def test_identity_migration_refusal_names_the_repairs_only_step():
    step = AuthorityError("identity_migration_required", "Apply the identity migration first.", 503).detail()["next_step"]
    assert (step["kind"], step["authority"]) == ("run_repairs_only", "deployment_operator")
    assert "./scripts/upgrade_database.sh --repairs-only" in step["message"]


PAGE_CONTRACT = Path(__file__).resolve().parents[2] / "config" / "refusal-next-step-kinds.json"
# Refusals of the review code that the task page shows but that need no sentence of its own, with the reason.
PAGE_WITHOUT_TEXT: dict[str, str] = {}


def test_the_lists_the_page_translates_are_the_servers():
    listed = json.loads(PAGE_CONTRACT.read_text(encoding="utf-8"))
    assert listed["merge_remedies"] == list(MERGE_REMEDIES)
    assert listed["merge_reads"] == list(MERGE_READS)
    assert listed["github_errors"] == list(GITHUB_ERROR_CODES)
    assert listed["github_next_actions"] == list(NEXT_ACTION_CODES)
    assert listed["github_check_states"] == list(GITHUB_CHECK_STATES)


def test_every_refusal_of_a_review_or_a_merge_is_listed_for_the_page():
    codes = refusal_codes_in(app_modules())
    walked = {code for code, where in codes.items()
              if where & {"services/task_brief_service.py", "services/delivery_merge_gate.py"}}
    assert {"delivery_merge_pending", "delivery_unidentified", "criterion_evidence_missing"} <= walked
    listed = set(json.loads(PAGE_CONTRACT.read_text(encoding="utf-8"))["page_refusal_codes"])
    missing = sorted(walked - listed - PAGE_WITHOUT_TEXT.keys())
    assert not missing, (f"Add these codes to page_refusal_codes in {PAGE_CONTRACT.name}, with a sentence in both "
                         f"languages, or to PAGE_WITHOUT_TEXT in this file with the reason: {missing}")


def test_the_shared_kind_contract_matches_the_catalogue():
    path = Path(__file__).resolve().parents[2] / "config" / "refusal-next-step-kinds.json"
    listed = json.loads(path.read_text(encoding="utf-8"))["kinds"]
    expected = {kind: {"authority": step["authority"], "message": step["message"]}
                for kind, step in catalogue.KINDS.items()}
    assert listed == expected
