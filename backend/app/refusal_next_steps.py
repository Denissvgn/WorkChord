"""The legal next step for every verification and review refusal, kept in one place.

A refusal names what went wrong; its ``next_step`` names what a person or agent may do
about it. Every REST envelope, MCP tool error and task action blocker takes its next step
from this catalogue, so the three never drift apart. A code with no entry here gets no
``next_step`` key, and a test fails when a refusal code in the source has no entry.

A code has one default step. A code that is raised for different causes also has named
variants, and the raise site that knows its cause picks the variant, so a step is never
offered where it would be refused. Each ``kind`` names one audience, instruction and set of
actions. The task page translates the instruction by its kind.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

# Who may use the next step. A person without the authority is told whom to ask.
AUTHORITY_OWNER_OPERATOR = "workspace_owner_or_operator"
AUTHORITY_PROJECT_GRANT = "workspace_owner_operator_or_project_manager"
# Grants or ends a workspace admin role: a signed-in owner or the admin key.
AUTHORITY_WORKSPACE_OWNER = "workspace_owner"
AUTHORITY_PROVENANCE_RECORDER = "owner_operator_project_manager_or_pm_agent"
AUTHORITY_REVIEWER = "reviewer_without_contribution"
AUTHORITY_VERIFIER = "assigned_agent_verifier"
AUTHORITY_EXECUTOR = "executing_agent"
AUTHORITY_TEAM_MANAGER = "project_manager_or_pm_agent"
AUTHORITY_OPERATOR = "workspace_operator"
AUTHORITY_DEPLOYMENT_OPERATOR = "deployment_operator"
AUTHORITY_ANY = "any_signed_in_member"
AUTHORITY_APPROVAL_RECORDER = "workspace_operator_or_pm_agent"

# The task page offers these two as forms; every other next step is text and a command.
UI_ACTION_RECORD_PROVENANCE = "record_provenance"
UI_ACTION_ACCEPT_AS_OWNER = "accept_as_owner"

_PROVENANCE_COMMANDS = {
    "rest": "POST /api/tasks/{task_id}/manual-provenance",
    "agent_rest": "POST /api/agent/planning/tasks/{task_id}/manual-provenance",
    "mcp": "agent_record_manual_provenance",
}
_OWNER_ACCEPT_COMMANDS = {"rest": "POST /api/tasks/{task_id}/owner-acceptance"}
_TASK_COMMANDS = {"rest": "POST /api/tasks/{task_id}/commands"}
_ASSIGN_VERIFIER_COMMANDS = {"rest": "POST /api/agent/assignments", "mcp": "agent_create_assignment"}
_REVIEW_QUEUE_COMMANDS = {"rest": "GET /api/agent/me/reviews", "mcp": "agent_get_my_reviews"}
_TEAM_STATUS_COMMANDS = {"rest": "GET /api/agent/team-setup/status", "mcp": "agent_get_team_setup_status"}
_PROJECT_ROLE_ROUTE = "PUT /api/auth/project-members/{project_id}/{principal_id}"
_WORKSPACE_ROLE_ROUTE = "PUT /api/auth/workspace-members/{principal_id}"


def _step(kind: str, authority: str, message: str, commands: dict[str, str] | None = None, ui_action: str | None = None):
    return {"kind": kind, "authority": authority, "message": message, "commands": commands or {}, "ui_action": ui_action}


_ACCEPT_AS_OWNER_POLICY = (
    "A workspace owner or operator can accept it as owner with a reason; the project policy stays on.")
_RECORD_PROVENANCE = _step(
    "record_provenance", AUTHORITY_PROVENANCE_RECORDER,
    "Record who executed the work and its exact commits with Record provenance. This task has no recorded runs, so a signed-in"
    " workspace owner, operator or project manager, or the project's PM agent, can record it; anyone else should ask one of them.",
    _PROVENANCE_COMMANDS, UI_ACTION_RECORD_PROVENANCE)
_ASSIGN_INDEPENDENT_VERIFIER = _step(
    "assign_independent_verifier", AUTHORITY_TEAM_MANAGER,
    "Assign a verifier that did not contribute to this work, whose profile and model publisher differ from every contributor,"
    " then have it review the task.", _ASSIGN_VERIFIER_COMMANDS)
_READY_TEAM_ACTOR = _step(
    "ready_team_actor", AUTHORITY_TEAM_MANAGER,
    "Read the team setup status: its non_ready_actors say which actors are not runtime-ready and its readiness_rule says why."
    " Ready those actors, then repeat the request.", _TEAM_STATUS_COMMANDS)

_PROGRESS_COMMANDS = {"rest": "POST /api/tasks/{task_id}/progress", "mcp": "agent_submit_my_work"}
_APPROVAL_READ_COMMANDS = {"rest": "GET /api/tasks/{task_id}/approvals", "mcp": "agent_get_task_approvals"}
_APPROVAL_RECORD_COMMANDS = {"rest": "POST /api/tasks/{task_id}/approvals", "mcp": "agent_record_owner_approval"}

NEXT_STEPS: dict[str, dict[str, Any]] = {
    "github_reads_not_configured": _step(
        "configure_github_reads", AUTHORITY_OWNER_OPERATOR,
        "A workspace owner or operator saves a GitHub token in Settings → GitHub, or allows reading public repositories"
        " without a token there. Then repeat the request. If you are neither, ask one of them.",
        {"rest": "PUT /api/system-settings/github"}),
    "supplier_account_not_set": _step(
        "assign_supplier_account", AUTHORITY_OPERATOR,
        "Choose the supplier account the agent uses in Team → Quotas.",
        {"rest": "PUT /api/supplier-accounts/{account_id}/actors/{actor_id}"}),
    "supplier_measurement_before_assignment": _step(
        "take_supplier_measurement", AUTHORITY_ANY,
        "Take a fresh quota measurement using the agent's assigned supplier account."),
    # The weekly window was reported with less use and a reset that a short session window could have.
    "possible_session_window": _step(
        "recheck_weekly_window", AUTHORITY_ANY,
        "Check that the reading is of the weekly window, not of a session window. If it was the weekly one, the recorded"
        " reset is wrong: report again after the reset the reading named, or have an admin record the observed usage"
        " with the correct reset time.", {"rest": "POST /api/supplier-accounts/{account_id}/observations"}),
    # A stored brief that no longer validates reads as no brief, so the task is not offered to agents.
    "brief_unreadable": _step(
        "rewrite_brief", AUTHORITY_ANY,
        "Write the task's structured brief again with a full update of the task, because the stored brief no longer passes"
        " validation and agents would see no brief.", {"rest": "PUT /api/tasks/{task_id}"}),
    # Scheduler-owned dates: a task update never sets them.
    "dates_set_by_scheduler": _step(
        "use_schedule_route", AUTHORITY_TEAM_MANAGER,
        "Start and end dates are set only by the scheduler, so this update is refused and nothing changed. Change the task's"
        " effort, dependencies or capacity inputs instead, then run the schedule route of its iteration.",
        {"rest": "POST /api/iterations/{iteration_id}/schedule", "mcp": "agent_apply_schedule"}),
    # A review needs resolved leaf work that is not replaced.
    "review_requires_resolved_leaf": _step(
        "resolve_work_first", AUTHORITY_ANY,
        "Review applies to uncanceled leaf work its executor resolved. Read the task's status: wait for the executor to submit"
        " the work as resolved, or review the leaf tasks instead of a summary, then review again.",
        {"rest": "GET /api/tasks/{task_id}"}),
    "task_blocked": _step(
        "unblock_task", AUTHORITY_ANY,
        "Read why the task is blocked. Once that reason no longer holds, unblock the task with a written reason, then repeat"
        " the request.", _TASK_COMMANDS),
    "task_replaced": _step(
        "review_replacement", AUTHORITY_ANY,
        "A replaced original is kept for audit and is never accepted. Review the replacement task the refusal names instead.",
        {"rest": "GET /api/tasks/{task_id}"}),
    # Acceptance waits for the work's evidence and prerequisites.
    "brief_evidence_stale": _step(
        "record_current_evidence", AUTHORITY_ANY,
        "The recorded evidence belongs to an earlier brief revision. Have the executor record progress against the task's"
        " current brief, then review again.", _PROGRESS_COMMANDS),
    "criterion_evidence_missing": _step(
        "record_criterion_evidence", AUTHORITY_ANY,
        "Every current acceptance criterion needs completed progress with evidence. Have the executor record each missing or"
        " outdated criterion with its evidence, then review again.", _PROGRESS_COMMANDS),
    "delivery_prerequisites_not_accepted": _step(
        "accept_delivery_prerequisites", AUTHORITY_REVIEWER,
        "Accept each delivery prerequisite this task waits for first: the task's delivery dependencies name them and why each"
        " one holds. Then accept this work again.", {"rest": "GET /api/tasks/{task_id}/delivery-dependencies"}),
    # The submission names a pull request but no single full commit, so no merge can ever be confirmed as it.
    "delivery_unidentified": _step(
        "resubmit_identified_delivery", AUTHORITY_ANY,
        "Check that the newest submission names its pull request and one full GitHub commit URL. If it does not, request"
        " changes so that the executor submits the work again with both. Then review the current submission again.",
        {"mcp": "agent_submit_my_work"}),
    "prerequisites_not_closed": _step(
        "close_prerequisites", AUTHORITY_REVIEWER,
        "Close each prerequisite the refusal names first: it is accepted once its own delivery merge is verified."
        " Then accept this work again.", {"rest": "GET /api/tasks/{task_id}"}),
    # Verification: publisher, candidate, independence.
    "verification_publisher_unverifiable": _step(
        "refresh_verifier_binding", AUTHORITY_VERIFIER,
        "Refresh the review assignment after any change to the reviewer's binding or profile, then submit the verdict again"
        " with the reviewer's own observed model, which must match its selected binding.", _REVIEW_QUEUE_COMMANDS),
    "verification_candidate_unverifiable": _step(
        "resubmit_artifact", AUTHORITY_ANY,
        "Link exactly one pull request to the task, or have the executor resubmit the artifact with a pull request or a"
        " GitHub compare URL, then ask for the review again."),
    "verification_independence_unverifiable": _step(
        "submit_own_verdict", AUTHORITY_VERIFIER,
        "The verdict must come from the assigned reviewer itself, submitted with its own observed model. If you are not the"
        " assigned reviewer, ask the project manager to assign you.", _REVIEW_QUEUE_COMMANDS),
    "verification_contributors_unverifiable": _step(
        "fix_candidate_commits", AUTHORITY_ANY,
        "Every commit of the candidate must be attributed to this task's executor and carry no Co-authored-by trailer. Have the"
        " executor resubmit the artifact with a pull request that holds only such commits, or retry once GitHub is reachable."),
    "verification_candidate_stale": _step(
        "refresh_review_assignment", AUTHORITY_VERIFIER,
        "Refresh the review assignment so it names the task's current candidate, then review that exact candidate.",
        _REVIEW_QUEUE_COMMANDS),
    "submission_head_stale": _step(
        "submit_current_head", AUTHORITY_EXECUTOR,
        "Submit again with the pull request in pr_url and its current head as commit_url. The refusal lists the recorded heads."
        " If the recorded head is missing or older than the last push, the pull request has to be read from GitHub first. A"
        " webhook does that by itself. Without one, the PM or a person with edit rights runs the task's GitHub catch-up. The"
        " same attempt then goes on, without a requeue.",
        {"rest": "POST /api/agent/me/work/submit", "mcp": "agent_submit_my_work"}),
    "verification_criterion_stale": _step(
        "refresh_review_criteria", AUTHORITY_VERIFIER,
        "Read the submitted brief for your current review assignment and submit the verdict again with each finding's"
        " exact criterion ID and submitted revision.", _REVIEW_QUEUE_COMMANDS),
    "verification_evidence_unavailable": _step(
        "acknowledge_review_evidence", AUTHORITY_VERIFIER,
        "Read the review's current evidence packet and submit the verdict acknowledging that exact packet; scoped evidence"
        " also needs a verifier that did not contribute to the work.", _REVIEW_QUEUE_COMMANDS),
    "verification_actor_not_independent": _ASSIGN_INDEPENDENT_VERIFIER,
    "verification_profile_not_independent": _ASSIGN_INDEPENDENT_VERIFIER,
    "verification_publisher_not_independent": _ASSIGN_INDEPENDENT_VERIFIER,
    "verification_specialist_skill_missing": _step(
        "assign_skilled_verifier", AUTHORITY_TEAM_MANAGER,
        "Assign a verifier whose profile holds the required specialist skill and that did not contribute to this work, then"
        " have it review the task.", _ASSIGN_VERIFIER_COMMANDS),
    "execution_publisher_unverifiable": _step(
        "submit_observed_model", AUTHORITY_EXECUTOR,
        "Submit the terminal command again with the model the agent observed. If the model binding changed during the run,"
        " report the interruption and the retained work instead.", {"mcp": "agent_submit_my_work"}),
    "reviewer_profile_mismatch": _step(
        "assign_matching_reviewer", AUTHORITY_TEAM_MANAGER,
        "Assign a reviewer that holds the requested profile; submitted rework names the independent reviewer profile it"
        " requires.", _ASSIGN_VERIFIER_COMMANDS),
    "reviewer_profile_missing": _step(
        "give_reviewer_profile", AUTHORITY_TEAM_MANAGER,
        "The reviewer has no profile. Give the reviewer actor a profile with the verification assignment mode, then assign it"
        " again.", _ASSIGN_VERIFIER_COMMANDS),
    "reviewer_profile_ambiguous": _step(
        "choose_reviewer_profile", AUTHORITY_TEAM_MANAGER,
        "More than one reviewer profile fits. Name the reviewer profile in the assignment.", _ASSIGN_VERIFIER_COMMANDS),
    "reviewer_profile_not_independent": _ASSIGN_INDEPENDENT_VERIFIER,
    "replacement_contribution_unattributed": _step(
        "attribute_carried_run", AUTHORITY_TEAM_MANAGER,
        "A run this replacement carries has no recorded profile or publisher, so the replacement stays held and even an owner"
        " cannot accept it. Attribute the carried run, or replace the task with a clean one."),
    # Review authority.
    "verified_publisher_review_required": _step(
        "accept_as_owner", AUTHORITY_OWNER_OPERATOR,
        "Assign an agent verifier to review this work; for work with no recorded runs, record provenance first so a verifier can"
        " be shown to be independent. A signed-in workspace owner or operator can instead accept it as owner with a reason,"
        " which needs no provenance; the project policy stays on.", _OWNER_ACCEPT_COMMANDS, UI_ACTION_ACCEPT_AS_OWNER),
    "accountable_review_required": _step(
        "repeat_with_override", AUTHORITY_OPERATOR,
        "Repeat the request with the X-Review-Override: true header and a written reason in X-Command-Reason (a reason that is"
        " not plain ASCII as utf-8'' followed by its percent-encoded UTF-8), or have a person review the work instead.",
        {"rest": "POST /api/tasks/{task_id}/review"}),
    "command_reason_malformed": _step(
        "encode_command_reason", AUTHORITY_ANY,
        "Send the reason as plain text, or write utf-8'' followed by the reason's UTF-8 bytes percent-encoded, for example"
        " utf-8''%D0%9F%D1%80%D0%B8%D1%87%D0%B8%D0%BD%D0%B0, and repeat the request."),
    "independent_review_required": _step(
        "use_another_reviewer", AUTHORITY_REVIEWER,
        "Ask a reviewer who did not execute or submit this work to review it; an agent reviewer must hold the verifier role."
        " An accountable operator may instead use the review override with a written reason."),
    "owner_acceptance_required": _step(
        "sign_in_as_owner", AUTHORITY_OWNER_OPERATOR,
        "Only a signed-in workspace owner or operator can accept as owner. Ask one of them to accept the task, or to assign an"
        " agent verifier."),
    "override_reason_required": _step(
        "add_override_reason", AUTHORITY_OWNER_OPERATOR,
        "Add a written reason for the owner acceptance and send it again.", _OWNER_ACCEPT_COMMANDS),
    "owner_override_not_required": _step(
        "use_ordinary_review", AUTHORITY_REVIEWER,
        "This project does not require a different review publisher, so accept the task with an ordinary review instead.",
        {"rest": "POST /api/tasks/{task_id}/review"}),
    # Team readiness and routing.
    "agent_team_actor_outside_topology": _step(
        "choose_team_actor", AUTHORITY_TEAM_MANAGER,
        "Choose an actor that is a runtime-ready member of the caller's current team. Read the team setup status: its"
        " non_ready_actors say which members are not ready and its readiness_rule says why, and the project's PM can add or"
        " ready the actor you need.", _TEAM_STATUS_COMMANDS),
    "rework_worker_outside_topology": _step(
        "restore_rework_worker_to_team", AUTHORITY_TEAM_MANAGER,
        "Check team setup status and restore the submitting worker as a runtime-ready member of the task's team before"
        " requeuing the handoff. Ask a workspace operator if you need help restoring membership.", _TEAM_STATUS_COMMANDS),
    "verifier_outside_topology": _step(
        "choose_team_verifier", AUTHORITY_TEAM_MANAGER,
        "Choose a verifier that is a runtime-ready member of the caller's current team, or have the project's PM add the"
        " verifier to the team. Read the team setup status for the members and what keeps each from being ready.",
        _TEAM_STATUS_COMMANDS),
    "verifier_not_runtime_ready": _READY_TEAM_ACTOR,
    "caller_not_runtime_ready": _step(
        "ready_caller_actor", AUTHORITY_TEAM_MANAGER,
        "The calling actor is not runtime-ready in its team. Read the team setup status: its non_ready_actors and"
        " readiness_rule say what is missing for the caller; the project's PM can make it ready, then repeat the request.",
        _TEAM_STATUS_COMMANDS),
    "caller_not_bound_to_topology": _step(
        "bind_caller_to_topology", AUTHORITY_OPERATOR,
        "The calling actor is not a member of any live team. A workspace operator can add it to the team in team setup; then"
        " repeat the request.", _TEAM_STATUS_COMMANDS),
    # Agent actors and profiles: routing gives an agent no work through a person's profile.
    "agent_profile_is_person": _step(
        "use_agent_or_hybrid_profile", AUTHORITY_OPERATOR,
        "Choose an agent or hybrid profile for this agent, or create one, then repeat the request; a person's profile"
        " cannot carry an agent's work.", {"rest": "GET /api/team-member-profiles", "mcp": "workspace_list_team_member_profiles"}),
    "profile_kind_person_agent_linked": _step(
        "relink_agent_before_person_kind", AUTHORITY_OPERATOR,
        "Keep this profile an agent or hybrid profile, or first link each agent that uses it to another agent or hybrid"
        " profile, then change its kind to person.", {"rest": "GET /api/agent/actors", "mcp": "agent_list_actor_roster"}),
    # A PM agent is never routed execution, rework or recovery work.
    "pm_work_execute_refused": _step(
        "remove_work_execute_from_pm", AUTHORITY_OPERATOR,
        "Repeat the request without the work:execute scope for this PM agent; to have work executed, give the scope to a"
        " worker agent. Read the actor roster for PM agents that still hold it and remove it from their scopes.",
        {"rest": "GET /api/agent/actors", "mcp": "agent_list_actor_roster"}),
    # An agent key reaches other members' team rows only through a workspace role; the refusal never widens its reads.
    "workspace_role_required": _step(
        "grant_agent_workspace_role", AUTHORITY_WORKSPACE_OWNER,
        "A workspace owner, or the admin key, gives this agent's principal (the principal_id in the refusal) the operator"
        " workspace role. Then repeat the request with the same agent key.",
        {"rest": _WORKSPACE_ROLE_ROUTE}),
    "model_aware_routing_preview_unavailable": _step(
        "ready_routing_topology", AUTHORITY_TEAM_MANAGER,
        "Model-aware routing is waiting for its team. Read the team setup status, ready the actors this refusal lists in"
        " topology_readiness, then repeat the preview.", _TEAM_STATUS_COMMANDS),
    # Manual provenance records.
    "manual_provenance_candidate_unverifiable": _step(
        "correct_provenance_candidate", AUTHORITY_PROVENANCE_RECORDER,
        "Correct the head commit, commit list, pull request or base commit named in this refusal so they are immutable GitHub"
        " URLs of one candidate, then record provenance again.", _PROVENANCE_COMMANDS, UI_ACTION_RECORD_PROVENANCE),
    "manual_provenance_execution_recorded": _step(
        "reconcile_recorded_execution", AUTHORITY_TEAM_MANAGER,
        "The task already has recorded execution, which supplies its own provenance, so a record is refused. Reconcile that"
        " execution, or replace the task with a clean one."),
    "manual_provenance_requires_resolved_work": _step(
        "resolve_before_provenance", AUTHORITY_ANY,
        "Record provenance only on resolved, uncanceled leaf work. Resolve the task first, then record it."),
    "manual_provenance_pr_not_task_evidence": _step(
        "link_pull_request_first", AUTHORITY_PROVENANCE_RECORDER,
        "Link the pull request to the task, as a GitHub link or a progress artifact, first; then record provenance again.",
        _PROVENANCE_COMMANDS, UI_ACTION_RECORD_PROVENANCE),
    "manual_provenance_executor_unknown": _step(
        "name_known_executor", AUTHORITY_PROVENANCE_RECORDER,
        "Name an executor that exists: a known person, or a known agent actor.", _PROVENANCE_COMMANDS,
        UI_ACTION_RECORD_PROVENANCE),
    "manual_provenance_executor_outside_project": _step(
        "name_project_executor", AUTHORITY_PROVENANCE_RECORDER,
        "Name an agent executor that is a member of the task's project or holds an assignment in it.", _PROVENANCE_COMMANDS,
        UI_ACTION_RECORD_PROVENANCE),
    "manual_provenance_executor_conflict": _step(
        "name_manual_executor", AUTHORITY_PROVENANCE_RECORDER,
        "The task is in manual execution, so a record can only name the person who executed it.", _PROVENANCE_COMMANDS,
        UI_ACTION_RECORD_PROVENANCE),
    "manual_provenance_human_recorder_required": _step(
        "record_as_signed_in_person", AUTHORITY_PROVENANCE_RECORDER,
        "A human executor can be recorded only by a signed-in workspace owner, operator or project manager, not by an agent.",
        {"rest": "POST /api/tasks/{task_id}/manual-provenance"}),
    "manual_provenance_record_limit": _step(
        "replace_overrecorded_task", AUTHORITY_TEAM_MANAGER,
        "The task already has the most provenance records review can read. Replace it with a clean task."),
    "manual_provenance_recorder_unattributable": _step(
        "fix_recorder_agent", AUTHORITY_TEAM_MANAGER,
        "The recording agent lacks a profile, binding or model publisher. Give its enabled model bindings a publisher, or have"
        " a person record the provenance."),
    "manual_provenance_executor_unattributable": _step(
        "fix_executor_agent", AUTHORITY_PROVENANCE_RECORDER,
        "The agent executor lacks a profile, binding or model publisher. Name a model binding of that actor whose catalog entry"
        " declares a publisher, on an actor with a profile.", _PROVENANCE_COMMANDS, UI_ACTION_RECORD_PROVENANCE),
    "provenance_recorder_required": _step(
        "ask_provenance_recorder", AUTHORITY_ANY,
        "Only a signed-in workspace owner, operator or project manager, or the project's PM agent, can record provenance. Ask"
        " one of them."),
    # An owner's approval, recorded by an operator or the project's PM agent on the owner's instruction.
    "owner_approval_required": _step(
        "record_owner_approval", AUTHORITY_APPROVAL_RECORDER,
        "Read this task's approvals: waiting_on names each prerequisite whose brief makes the owner's approval a start gate."
        " Once the owner approves it, a workspace operator or the project's PM agent records that approval on the"
        " prerequisite; then start this work again.", _APPROVAL_READ_COMMANDS),
    "approval_recorder_required": _step(
        "ask_approval_recorder", AUTHORITY_ANY,
        "Only a workspace operator or the project's PM agent can record an owner's approval. Ask one of them to record it on"
        " the owner's instruction."),
    "approval_reason_required": _step(
        "give_approval_reason", AUTHORITY_APPROVAL_RECORDER,
        "Repeat the request with a written reason, in the body or the X-Command-Reason header (a reason that is not plain ASCII"
        " as utf-8'' followed by its percent-encoded UTF-8), that says why the approval is recorded.", _APPROVAL_RECORD_COMMANDS),
    "approval_revision_stale": _step(
        "confirm_approved_revision", AUTHORITY_APPROVAL_RECORDER,
        "Read the task again and confirm that the owner approved its current brief and artifact revisions, then record the"
        " approval with those revisions.", {"rest": "GET /api/tasks/{task_id}"}),
    "approval_requires_leaf_work": _step(
        "approve_leaf_work", AUTHORITY_APPROVAL_RECORDER,
        "Record the owner's approval on the leaf task that holds the approved work, not on its summary."),
    "approval_record_limit": _step(
        "read_recorded_approvals", AUTHORITY_ANY,
        "This task already holds the most approvals a read returns. Read the recorded approvals instead of adding another one.",
        _APPROVAL_READ_COMMANDS),
    "observation_actor_unverifiable": _step(
        "name_actor_through_run", AUTHORITY_ANY,
        "Name an actor through a run or an assignment of a task you can read, then record the observation again."),
    # Every raise site (managed authority, identity bootstrap and integrations) refuses with the same cause: the workspace
    # authority row has no operator yet, which only the repair step sets up on a fresh or unrepaired database.
    "identity_migration_required": _step(
        "run_repairs_only", AUTHORITY_DEPLOYMENT_OPERATOR,
        "The deployment operator runs the repair step once the migration step has finished: with DATABASE_PROCESS_ROLE=repair,"
        " run ./scripts/upgrade_database.sh --repairs-only (Compose runs it as the repair service). Then repeat the request."),
    # An agent on a managed workspace whose principal holds no project role (app.project_access). The notice names the
    # principal; the server never grants a role by itself.
    "no_project_membership": _step(
        "ask_for_project_role", AUTHORITY_PROJECT_GRANT,
        "Ask a workspace owner or operator, or the manager of the project this agent works in, to give the agent's principal"
        " a project role with a written reason; the server never grants one by itself. Then repeat the request.",
        {"rest": _PROJECT_ROLE_ROUTE}),
    # POST /api/agent/runs stays published for admin callers; every other agent uses the atomic begin.
    "legacy_run_start_disabled": _step(
        "use_atomic_begin", AUTHORITY_EXECUTOR,
        "Start assigned work with the atomic begin, which claims the task and starts its run in one step; the legacy run"
        " start is kept only for admin callers.",
        {"rest": "POST /api/agent/me/work/begin", "mcp": "agent_begin_my_work"}),
    # An agent key changes project roles only for other principals and only within its own role on that project.
    "project_role_self_change": _step(
        "ask_owner_for_own_project_role", AUTHORITY_OWNER_OPERATOR,
        "An agent never changes its own project role. Ask a workspace owner or operator, or a person with the admin key, to"
        " grant or revoke the role of this agent's principal with a written reason.",
        {"rest": _PROJECT_ROLE_ROUTE}),
    "project_role_above_own": _step(
        "ask_owner_for_project_role_change", AUTHORITY_OWNER_OPERATOR,
        "This role change reaches beyond the agent's own role on the project: a manager agent changes every role, any other"
        " agent only its own role. Ask a workspace owner or operator, or a person with the admin key, to make the change.",
        {"rest": _PROJECT_ROLE_ROUTE}),
}

# Steps a raise site picks when it knows the cause, by name. ``record_provenance`` is chosen only where the refusal already
# names the manual provenance remedy, because a record is refused for work with recorded runs or execution.
VARIANTS: dict[str, dict[str, Any]] = {
    "record_provenance": _RECORD_PROVENANCE,
    "resubmit_artifact": NEXT_STEPS["verification_candidate_unverifiable"],
    "carried_run_unattributed": NEXT_STEPS["replacement_contribution_unattributed"],
    "give_verifier_publisher": _step(
        "give_verifier_publisher", AUTHORITY_TEAM_MANAGER,
        "The verifier's model binding declares no publisher, so independence cannot be shown. Give an enabled binding of the"
        " verifier a catalog entry with a publisher, then assign it again.", _ASSIGN_VERIFIER_COMMANDS),
    "runs_submit_candidate": _step(
        "runs_submit_candidate", AUTHORITY_EXECUTOR,
        "The task's recorded agent runs must supply a submitted repository candidate. Have the executing agent resubmit its"
        " work with its pull request or commits; a provenance record cannot replace a run.", {"mcp": "agent_submit_my_work"}),
    "retry_candidate_check": _step(
        "retry_candidate_check", AUTHORITY_VERIFIER,
        "The candidate could not be verified on GitHub. Retry the verdict once GitHub is reachable; if it keeps failing, have"
        " the executor resubmit the artifact with the exact pull request or compare URL.", _REVIEW_QUEUE_COMMANDS),
    "unrecorded_publisher": _step(
        "unrecorded_publisher", AUTHORITY_OWNER_OPERATOR,
        "No contributing run or execution records a model publisher, so independence cannot be shown. " + _ACCEPT_AS_OWNER_POLICY
        + " Otherwise redo the work so a run records its observed model.", _OWNER_ACCEPT_COMMANDS, UI_ACTION_ACCEPT_AS_OWNER),
    "profile_evidence_missing": _step(
        "profile_evidence_missing", AUTHORITY_OWNER_OPERATOR,
        "A contributing run or the reviewer has no recorded profile, which a provenance record cannot add. Give the verifier a"
        " profile and assign it again; for runs that never recorded a profile, " + _ACCEPT_AS_OWNER_POLICY[0].lower()
        + _ACCEPT_AS_OWNER_POLICY[1:], _OWNER_ACCEPT_COMMANDS),
    # A signed-in person, or the trusted-local browser, refused an agent read for want of a workspace role. Their session
    # is valid, so the refusal is 403 and names whom to ask instead of sending them to sign in again.
    "ask_for_workspace_role": _step(
        "ask_for_workspace_role", AUTHORITY_WORKSPACE_OWNER,
        "Ask a workspace owner to give you a workspace role (the principal_id in the refusal names you); a project role"
        " alone does not admit you. Then repeat the request.",
        {"rest": _WORKSPACE_ROLE_ROUTE}),
    # Work reads, such as the agent assignments, admit a project role as well as a workspace role.
    "ask_for_project_or_workspace_role": _step(
        "ask_for_project_or_workspace_role", AUTHORITY_PROJECT_GRANT,
        "Ask a workspace owner or operator, or the manager of the project whose work you need for a role in that project. You can also"
        " ask a workspace owner for a workspace role. The principal_id in the refusal identifies you. Then repeat the request.",
        {"rest": _PROJECT_ROLE_ROUTE, "workspace_rest": _WORKSPACE_ROLE_ROUTE}),
    "ask_for_workspace_admin": _step(
        "ask_for_workspace_admin", AUTHORITY_WORKSPACE_OWNER,
        "Ask a workspace owner to give you the owner or operator workspace role (the principal_id in the refusal names"
        " you); on a trusted-local workspace, confirm admin access with a local admin code under Settings, Access, Admin"
        " access. Then repeat the request.",
        {"rest": _WORKSPACE_ROLE_ROUTE}),
    # An agent without a usage-report scope cannot record its harness quota; the REST route and the MCP tool refuse alike.
    "report_quota_scope": _step(
        "grant_quota_report_scope", AUTHORITY_OPERATOR,
        "Ask a workspace operator to give this agent a role preset that holds one of the scopes the refusal names"
        " (work:execute, verification:write, tasks:write, planning:write or admin), or to change its scopes. Then report"
        " the usage again.",
        _TEAM_STATUS_COMMANDS),
    # A summary keeps the start gate its brief had as leaf work, and no approval can be recorded on it.
    "move_approval_gate": _step(
        "move_approval_gate", AUTHORITY_TEAM_MANAGER,
        "This prerequisite is a summary, so no approval can be recorded on it. Set owner_approval_gate to false in its brief."
        " To keep the gate, set it on the leaf task the owner approves and make the waiting work depend on that task.",
        {"rest": "PUT /api/tasks/{task_id}/brief"}),
    # An owner or operator who did the work by hand, in a project that needs no different review publisher.
    "accept_own_work": _step(
        "accept_own_work_as_owner", AUTHORITY_OWNER_OPERATOR,
        "You did this work yourself, so accept it as owner with a reason. The acceptance is recorded as an owner override,"
        " not as an independent review. If you want an independent review instead, ask someone who did not contribute.",
        _OWNER_ACCEPT_COMMANDS, UI_ACTION_ACCEPT_AS_OWNER),
    "record_own_evidence": _step(
        "record_own_evidence", AUTHORITY_OWNER_OPERATOR,
        "Set every current acceptance criterion to Implemented (completed), add its evidence and save the progress. Then accept"
        " the task as owner.", {"rest": "POST /api/tasks/{task_id}/progress"}),
    "finish_own_work": _step(
        "finish_own_work", AUTHORITY_OWNER_OPERATOR,
        "Finish the work first: save the evidence of every criterion and submit the task for review. Then accept it as owner.",
        # Finishes work started either way; the manual command refuses work the status control started.
        {"rest": "PUT /api/tasks/{task_id}/status"}),
    "resume_deferred_work": _step(
        "resume_deferred_work", AUTHORITY_ANY,
        "This work is deferred, so it cannot be finished yet. Clear Deferred on the task, or on its parent task, then"
        " finish the work and accept it as owner."),
    "reopen_canceled_work": _step(
        "reopen_canceled_work", AUTHORITY_ANY,
        "This task is canceled. If its work counts after all, reopen it with a reason and finish it again before it is"
        " accepted.", _TASK_COMMANDS),
    # A demo refuses every read of GitHub, so no setting is offered.
    "demo_reads_no_github": _step(
        "demo_reads_no_github", AUTHORITY_ANY,
        "A demo workspace never reads GitHub, and no setting changes that. To read a pull request, use a workspace that is"
        " not a demo."),
    "enable_routing_mode": _step(
        "enable_routing_mode", AUTHORITY_DEPLOYMENT_OPERATOR,
        "Model-aware routing is switched off for this deployment. The deployment operator sets MODEL_AWARE_ROUTING_MODE to"
        " shadow or enforced and restarts the backend; previews work in either mode."),
}


def _index_kinds(defaults: dict[str, dict[str, Any]], variants: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Index definitions by public kind and report both catalogue locations on a conflict."""
    kinds: dict[str, dict[str, Any]] = {}
    locations: dict[str, str] = {}
    for catalogue_name, entries in (("NEXT_STEPS", defaults), ("VARIANTS", variants)):
        for key, step in entries.items():
            kind = step["kind"]
            location = f"{catalogue_name}[{key!r}]"
            if kind not in kinds:
                kinds[kind] = step
                locations[kind] = location
            elif kinds[kind] != step:
                changed = ", ".join(field for field in step if step[field] != kinds[kind].get(field))
                raise ValueError(f"Refusal next-step kind {kind!r} has conflicting definitions at "
                                 f"{locations[kind]} and {location} ({changed}).")
    return kinds


KINDS = _index_kinds(NEXT_STEPS, VARIANTS)

# Strings that look like refusal codes in the source but are not refusals.
NOT_REFUSAL_CODES = frozenset({
    "verification_code", "verification_path", "verification_burden", "verification_burden_axis", "verification_required",
    "candidate_unverifiable", "manual_provenance_event_id", "manual_provenance_record", "manual_provenance_recorded",
    "owner_acceptance_override", "owner_acceptance_override_task_ids", "owner_override_accepted", "reviewer_profile_id",
    "reviewer_profile_ids",
    # Routing-check issue codes: reported inside a routing check (and a routing_inconsistent
    # refusal's routing_check), each with its own message and a suggested routing.
    "reviewer_profile_is_assignee_profile", "reviewer_profile_lacks_model",
})


class ReviewRefused(ValueError):
    """A review or acceptance refused for one specific cause.

    It is a ``ValueError`` with the same message as before, so callers that only know
    value errors keep working; the code and the catalogue's next step travel with it.
    """

    def __init__(self, code: str, message: str, *, task_id: int | None = None, step: str | None = None):
        self.code, self.task_id, self.step = code, task_id, step
        super().__init__(message)

    def detail(self) -> dict[str, Any]:
        if self.step is not None:
            return {"code": self.code, "message": str(self),
                    "next_step": next_step_for(self.code, task_id=self.task_id, variant=self.step)}
        return with_next_step({"code": self.code, "message": str(self)}, task_id=self.task_id)


def _fill(step: dict[str, Any], task_id: int | None) -> dict[str, Any]:
    step = deepcopy(step)
    if task_id is not None:
        step["commands"] = {key: value.replace("{task_id}", str(task_id)) for key, value in step["commands"].items()}
    return step


def next_step_for(code: str | None, *, task_id: int | None = None, variant: str | None = None) -> dict[str, Any] | None:
    """The machine-readable next step for a refusal code, or None when the code has none.

    ``variant`` names the step the raise site chose for its cause; an unknown name is a
    programming error. ``{task_id}`` in a command is filled in when the task is known and
    left as a path template otherwise.
    """
    if variant is not None:
        return _fill(VARIANTS[variant], task_id)
    entry = NEXT_STEPS.get(code or "")
    return None if entry is None else _fill(entry, task_id)


def approval_record_commands(task_id: int) -> dict[str, str]:
    """The route and the tool that record an owner's approval of this task."""
    return {key: value.replace("{task_id}", str(task_id)) for key, value in _APPROVAL_RECORD_COMMANDS.items()}


def with_next_step(detail: dict[str, Any], *, task_id: int | None = None) -> dict[str, Any]:
    """Add the code's next step to a refusal envelope that does not carry one yet."""
    if "next_step" in detail:
        return detail
    step = next_step_for(detail.get("code"), task_id=task_id)
    return detail if step is None else {**detail, "next_step": step}
