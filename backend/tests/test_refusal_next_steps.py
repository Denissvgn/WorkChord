"""Every verification and review refusal names the legal next step, over REST, MCP and the task page."""

import json
import re
from pathlib import Path

import pytest

from app import refusal_next_steps as catalogue
from app.authority import AuthorityError
from app.commands import PlanningConflict
from app.main import app
from app.mcp_server import _structured_tool_error, mcp
from app.refusal_next_steps import NEXT_STEPS, NOT_REFUSAL_CODES, next_step_for
from app.services.agent_routing_rollout import AgentRoutingRolloutService
from app.services.agent_routing_service import AgentRoutingConflictError, AgentRoutingService
from app.services.agent_team_setup_service import AgentTeamSetupConflictError

APP_DIR = Path(__file__).resolve().parents[1] / "app"
# A quoted string that is shaped like a verification or review refusal code.
CODE_SHAPE = re.compile(
    r"""["']((?:verification_[a-z_]+)|(?:[a-z_]+_review_required)|(?:[a-z_]+_unverifiable)|(?:[a-z_]*outside_topology)"""
    r"""|(?:caller_not_[a-z_]+)|(?:verifier_(?:not|outside)_[a-z_]+)|(?:model_aware_routing_preview_unavailable)"""
    r"""|(?:manual_provenance_[a-z_]+)|(?:provenance_recorder_required)|(?:reviewer_profile_[a-z_]+)"""
    r"""|(?:replacement_contribution_[a-z_]+)|(?:owner_(?:acceptance|override)_[a-z_]+)|(?:override_reason_required)|(?:prerequisites_not_closed)"""
    r"""|(?:review_requires_resolved_leaf)|(?:delivery_prerequisites_not_accepted)|(?:brief_evidence_stale)|(?:criterion_evidence_missing)|(?:task_replaced)"""
    r"""|(?:owner_approval_required)|(?:approval_(?:recorder|reason)_required)|(?:approval_revision_stale)|(?:approval_requires_leaf_work)"""
    r"""|(?:agent_profile_is_person)|(?:profile_kind_person_agent_linked)|(?:pm_work_execute_refused)"""
    r"""|(?:approval_record_limit)|(?:identity_migration_required)|(?:workspace_role_required)|(?:no_project_membership)|(?:brief_unreadable)|(?:dates_set_by_scheduler))["']""")
REQUIRED = {
    "verification_publisher_unverifiable", "verification_candidate_unverifiable", "verification_independence_unverifiable",
    "verified_publisher_review_required", "accountable_review_required", "independent_review_required",
    "agent_team_actor_outside_topology", "model_aware_routing_preview_unavailable",
    "verifier_outside_topology", "caller_not_runtime_ready", "reviewer_profile_mismatch", "replacement_contribution_unattributed",
    "rework_worker_outside_topology", "verification_criterion_stale",
    "owner_acceptance_required", "override_reason_required", "owner_override_not_required", "provenance_recorder_required",
    "manual_provenance_execution_recorded", "manual_provenance_requires_resolved_work", "manual_provenance_pr_not_task_evidence",
    "manual_provenance_executor_unknown", "manual_provenance_executor_outside_project", "manual_provenance_executor_conflict",
    "manual_provenance_human_recorder_required", "dates_set_by_scheduler", "agent_profile_is_person", "profile_kind_person_agent_linked",
    "pm_work_execute_refused", "identity_migration_required", "workspace_role_required", "no_project_membership",
    "owner_approval_required", "approval_recorder_required", "approval_reason_required", "approval_revision_stale",
    "brief_unreadable",
}


def source_refusal_codes():
    found = set()
    for path in APP_DIR.rglob("*.py"):
        if "migrations" in path.parts or path.name == "refusal_next_steps.py":
            continue
        found.update(CODE_SHAPE.findall(path.read_text(encoding="utf-8")))
    return found - NOT_REFUSAL_CODES


def test_every_verification_refusal_code_in_the_source_has_a_next_step():
    codes = source_refusal_codes()
    assert REQUIRED <= codes, "the scan no longer finds the refusals this guard exists for"
    missing = sorted(codes - set(NEXT_STEPS))
    assert not missing, f"These refusal codes have no next step in app/refusal_next_steps.py: {missing}"


def test_the_catalogue_names_no_code_the_source_no_longer_raises():
    stale = sorted(set(NEXT_STEPS) - source_refusal_codes())
    assert not stale, f"Remove next steps for codes nothing raises: {stale}"


def route_templates():
    return {f"{method.upper()} {path}" for path, item in app.openapi()["paths"].items() for method in item}


async def mcp_tool_names():
    return {tool.name for tool in await mcp.list_tools()}


async def test_every_next_step_is_a_sentence_with_commands_that_exist():
    routes, tools = route_templates(), await mcp_tool_names()
    for code, step in {**NEXT_STEPS, **{f"variant:{name}": step for name, step in catalogue.VARIANTS.items()}}.items():
        assert set(step) == {"kind", "authority", "message", "commands", "ui_action"}, code
        assert step["kind"] and step["authority"], code
        assert step["message"].endswith(".") and len(step["message"].split()) >= 8, code
        assert step["ui_action"] in {None, catalogue.UI_ACTION_RECORD_PROVENANCE, catalogue.UI_ACTION_ACCEPT_AS_OWNER}, code
        for channel, command in step["commands"].items():
            if channel == "mcp":
                assert command in tools, (code, command)
            else:
                verb, _, path = command.partition(" ")
                assert f"{verb} {path.split(' ')[0]}" in routes, (code, command)


def test_a_kind_names_exactly_one_sentence_so_the_page_can_translate_it_by_kind():
    sentences = {}
    for step in [*NEXT_STEPS.values(), *catalogue.VARIANTS.values()]:
        assert sentences.setdefault(step["kind"], step["message"]) == step["message"], step["kind"]


def test_the_provenance_record_is_offered_only_where_the_refusal_names_that_remedy():
    source = (APP_DIR / "services" / "review_provenance.py").read_text(encoding="utf-8")
    assert source.count('step="record_provenance"') == source.count("remedy=remedy(") >= 2
    # No default step sends a verification refusal to a record that work with runs would be refused.
    for code in ("verification_publisher_unverifiable", "verification_candidate_unverifiable",
                 "verification_independence_unverifiable", "verification_contributors_unverifiable"):
        assert NEXT_STEPS[code]["ui_action"] is None
        assert "manual-provenance" not in " ".join(NEXT_STEPS[code]["commands"].values())


async def test_a_disabled_deployment_switch_is_the_deployment_operators_step_not_team_readiness():
    from types import SimpleNamespace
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


def test_the_shared_kind_list_matches_the_kinds_the_catalogue_returns():
    """The interface tests read config/refusal-next-step-kinds.json, so it must hold exactly the catalogue's kinds."""
    listed = json.loads((Path(__file__).resolve().parents[2] / "config" / "refusal-next-step-kinds.json").read_text(encoding="utf-8"))["kinds"]
    served = sorted({step["kind"] for step in [*NEXT_STEPS.values(), *catalogue.VARIANTS.values()]})
    assert listed == served, (
        f"config/refusal-next-step-kinds.json and the catalogue differ; missing from the file: {sorted(set(served) - set(listed))},"
        f" not served any more: {sorted(set(listed) - set(served))}")
