"""Reconcile an independent review of a journaled GitHub submission."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re

import httpx

from app.cli.iteration_ci import Hold, digest, load_json
from app.cli.iteration_publish import (
    GitHubCli, VERIFIED, _endpoint, _journal_lock, _matches_submitted_evidence,
    _provider_revision_events, _verified_observation, _write_atomic, validate_provider_candidate,
)
from app.schemas.agent import AgentReviewVerdict, AgentTaskAssignmentCreate
from app.services.github_status_service import GitHubStatusService


VERDICT = "/agent/me/reviews/verdict"
MERGE_CLOSE = "/agent/me/reviews/merge-close"
REVIEW_FEATURES = {"agent-capabilities-v1", "actor-task-assignments", "agent-team-master-v1", "canonical-task-brief-v1",
                   "complete-task-context", "review-provenance-v1", "snapshot-pagination-v1", "typed-rework-recovery",
                   "verification-v1"}
# The review path the runner follows when WorkChord advertises no non-closing
# approval: keep the exact assessment locally and post the closing verdict only
# after WorkChord records the verified merge of the reviewed head.
VERDICT_AFTER_MERGE = "verdict-after-merge"
# With a non-closing approval, the pass of the open PR is recorded by WorkChord
# before the merge and the reviewer closes the task from its receipt afterwards.
SERVER_APPROVAL = "server-approval"
MERGE_APPROVAL_FEATURE = "merge-approval-receipt-v1"
SERVER_APPROVAL_FEATURES: frozenset[str] = frozenset({MERGE_APPROVAL_FEATURE})
RENEW_FEATURES = {"actor-task-assignments", "actor-roster-v1", "complete-task-context", "github-reconciliation-v1"}


def _candidate(submission):
    if submission["schema_version"] != 2 or submission["stage"] != VERIFIED:
        raise Hold("Review requires the coordinator-verified submission journal")
    _verified_observation(submission)
    task = submission["submission_readback"]["task"]
    validate_provider_candidate(submission["pr"], submission)
    if not all(re.fullmatch("[0-9a-f]{40}", submission[key]) for key in ("head", "base_head")):
        raise Hold("Review requires full GitHub head and base revisions")
    run = submission["submission_readback"]["run"]
    if (run["id"] != submission["run_id"] or run["task_id"] != task["id"]
            or run["assignment_id"] != submission["assignment_id"] or run["actor_id"] != submission["actor_id"]
            or run["pr_url"] != submission["pr"]["url"]
            or run["commit_url"] != f"https://github.com/{submission['repository']}/commit/{submission['head']}"):
        raise Hold("Submission run does not identify the reviewed delivery")
    candidate = {key: submission[key] for key in (
        "instance", "task_id", "project_id", "iteration_id", "repository", "base", "base_head",
        "branch", "head", "run_id",
    )}
    return {**candidate, "pr_url": run["pr_url"], "brief_revision": task["brief_revision"],
            "artifact_revision": task["artifact_revision"], "task_version": task["version"]}


def _observation(submission):
    repo, number = submission["repository"], submission["pr"]["number"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repo) or repo.split("/")[1] in {".", ".."}:
        raise Hold("Invalid journaled GitHub repository")
    raw = GitHubCli().read_pull_request(repo, number)
    facts = GitHubStatusService.observation_from_payload(raw)
    # A provisional merge_commit_sha is common on open PRs.
    merged = raw["merged"] is True
    matches = (raw["number"] == number and raw["html_url"] == submission["pr"]["url"]
               and all(raw[end]["repo"]["full_name"].casefold() == repo.casefold() for end in ("head", "base"))
               and facts["head_ref"] == submission["branch"] and facts["head_sha"] == submission["head"]
               and facts["base_ref"] == submission["base"])
    if merged and (raw["state"] != "closed" or raw["draft"] is not False or not raw["merged_at"]
                   or not re.fullmatch("[0-9a-f]{40}", raw.get("merge_commit_sha") or "")):
        raise Hold("GitHub merge observation is incomplete")
    if type(raw["merged"]) is not bool or type(raw["draft"]) is not bool or raw["state"] not in {"open", "closed"}:
        raise Hold("Unknown GitHub pull request state")
    if merged:
        state = "merged"
    elif raw["state"] == "closed":
        state = "closed_unmerged"
    else:
        state = "draft" if raw["draft"] else "open"
    return {"state": state, "matches": matches, "pr_url": raw["html_url"], "head": facts["head_sha"],
            "target": facts["base_ref"], "merge_commit_sha": facts["merge_commit_sha"] if merged else None,
            "merged_at": facts["merged_at"] if merged else None}


def _response(response):
    if not response.is_success:
        detail = None
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            pass
        code = detail.get("code") if isinstance(detail, dict) else None
        suffix = f" ({code})" if isinstance(code, str) and re.fullmatch(r"[a-z_]{1,80}", code) else ""
        raise Hold(f"Reviewer operation refused with HTTP {response.status_code}{suffix}; reconcile the assignment")
    return response.json()


def _validate_assessment(packet, candidate, actor, submission):
    if set(packet) != {"candidate", "reviewer_id", "verdict"}:
        raise Hold("Supply candidate, reviewer_id and verdict in the independent assessment")
    if packet["candidate"] != candidate or packet["reviewer_id"] != actor["id"]:
        raise Hold("Assessment names another reviewer or candidate revision")
    body = AgentReviewVerdict.model_validate(packet["verdict"]).model_dump(exclude_none=True)
    # The submission version identifies the artifact. A reviewer first assigned
    # after ingestion assesses that submission from a newer, server-issued fence.
    if body["expected_task_version"] < candidate["task_version"] or not (body.get("observed_model") or "").strip():
        raise Hold("Assessment needs a verification fence at or after submission and the reviewer's observed model")
    results = body["evidence"]["criteria"]
    expected = {(row["criterion_id"], row["criterion_revision"]) for row in submission["submission_payload"]["criterion_progress"]}
    if (len(results) != len(expected) or {(row["id"], row["revision"]) for row in results} != expected
            or any(row["result"] not in {"pass", "fail", "not_checked"} or not row["note"].strip() for row in results)):
        raise Hold("Review requires a finding for every current criterion revision")
    if body["verdict"] == "pass":
        trace = body["evidence"]["delivery_trace"]
        if any(row["result"] != "pass" for row in results) or trace["result"] != "pass" or not trace["note"].strip():
            raise Hold("Passing assessment requires passing criteria and delivery trace")
    elif body.get("rework_actor_id") != submission["actor_id"]:
        raise Hold("Rejection must return to the submitting worker")
    return body


def _provider_revisions(submission, context):
    task = context["task"]
    if not _matches_submitted_evidence(submission, task):
        raise Hold("Current task or evidence differs from the submitted candidate")
    events = _provider_revision_events(submission, task, context["timeline"])
    return [event["payload"]["version"] for event in events]


def _check_server_merge(context, submission, observed):
    task = context["task"]
    pull, = [row for row in task["external_links"] if row["url"] == submission["pr"]["url"]]
    facts = pull["metadata_json"]
    if (pull["status"] != "merged" or facts.get("merged") is not True or facts.get("status_refresh_error")
            or facts.get("observation_source") not in {"refresh", "webhook"}
            or facts.get("head_sha") != observed["head"] or facts.get("head_ref") != submission["branch"]
            or facts.get("base_ref") != observed["target"] or facts.get("merge_commit_sha") != observed["merge_commit_sha"]
            or facts.get("merged_at") != observed["merged_at"]):
        raise Hold("Awaiting matching WorkChord provider observation. PM can catch up once before renewing verification")


def _assignment_identity(row):
    return {key: row[key] for key in ("actor_id", "task_id", "purpose", "reviewer_profile_id",
                                      "model_binding_id", "model_binding_revision")}


def _selection_inputs(selection):
    if not selection:
        return selection
    # WorkChord hashes task_version into its selection digest. All other
    # candidate facts, contributor identities, model and evidence must match.
    candidate = selection["candidate"]
    return {**selection, "candidate": {k: v for k, v in candidate.items() if k not in {"digest", "task_version"}}}


def _same_review(left, right):
    return (_assignment_identity(left) == _assignment_identity(right)
            and _selection_inputs(left["review_selection"]) == _selection_inputs(right["review_selection"]))


def _cancelled_assignment(client, submission, actor, assignment_id):
    params = {"task_id": submission["task_id"], "actor_id": actor["id"], "purpose": "verification", "state": "cancelled"}
    while True:
        page = _response(client.get("agent/assignments/page", params=params))
        for row in page["items"]:
            if row["id"] == assignment_id:
                return row
        cursor = page["next_cursor"]
        if not page["has_more"] or not cursor or cursor == params.get("cursor"):
            raise Hold("WorkChord does not confirm cancellation of the exact prior verification assignment")
        params["cursor"] = cursor


def _check_assignment(client, submission, actor, body):
    items = _response(client.get("agent/me/reviews", params={"limit": 1}))["items"]
    if not items or items[0]["assignment"]["task_id"] != submission["task_id"]:
        raise Hold("This task must be first in the reviewer's verification queue")
    item = items[0]
    current = item["assignment"]
    context = _response(client.get(f"agent/tasks/{submission['task_id']}/context",
                                   params={"assignment_id": current["id"]}))
    # The queue also reports the verifier's declared runtime sessions, which the
    # task context does not read. They describe the reviewer's runtime, not the assignment.
    assigned = {key: value for key, value in current.items() if key not in {"harness", "harness_sessions"}}
    if (context["assignment"] != assigned or context["task"]["version"] != item["task"]["version"]
            or current["actor_id"] != actor["id"] or current["purpose"] != "verification"
            or current["state"] not in {"queued", "accepted"}):
        raise Hold("The assigned reviewer context changed during the queue read")
    versions = _provider_revisions(submission, context)
    original = current
    if current["id"] != body["assignment_id"]:
        original = _cancelled_assignment(client, submission, actor, body["assignment_id"])
        if (not versions or original["state"] != "cancelled" or current["id"] <= original["id"]
                or not _same_review(current, original)):
            raise Hold("Replacement verification ownership differs from the assessed candidate, evidence or reviewer")
    if original["task_version"] != body["expected_task_version"]:
        raise Hold("Original assignment fence differs from the assessment")
    for row in (submission["submission_readback"]["assignment"], original):
        if row.get("reviewer_profile_id") not in (None, actor.get("profile_id")):
            raise Hold("Reviewer profile differs from the assigned profile")
    owner = context["task"].get("owner_profile_id")
    worker = submission["submission_readback"]["run"].get("execution_provenance") or {}
    if actor.get("profile_id") in {owner, worker.get("profile_id")} - {None}:
        raise Hold("Reviewer must be independent of the task owner and submitting profile")
    selection = original.get("review_selection")
    if worker.get("different_publisher_required") and not selection:
        raise Hold("WorkChord requires an independently selected reviewer for this run")
    if selection and body["verdict"] == "pass":
        selected = selection["candidate"]
        if (selected["commit_url"] != submission["submission_readback"]["run"]["commit_url"]
                or selected["pr_url"] != submission["pr"]["url"] or selected["digest"] != body.get("reviewed_candidate_digest")
                or (selection.get("review_evidence") or {}).get("packet_sha256") != body.get("reviewed_packet_sha256")
                or body["observed_model"] not in (selection["reviewer"]["catalog_key"], selection["reviewer"]["configured_model_alias"])):
            raise Hold("Assessment does not cover the selected model, evidence and candidate")
    # The context describes execution start blockers. The review queue owns verdict eligibility.
    blocked = item["blocker_codes"]
    return original, current, context, versions, blocked


def _attempts(slot):
    return "attempts" if slot == "request" else f"{slot}_attempts"


def _in_flight(state, slot):
    """A retained command whose effect is unknown or confirmed; only a 409 refusal permits a new one."""
    return slot in state and state[_attempts(slot)][-1]["status"] != 409


def _post_review(client, journal, state, path, payload, slot="request"):
    key = state.get(slot, {}).get("key") or "iteration-review-" + digest([path, state["assessment"], payload])
    request = {"path": path, "body": payload, "key": key}
    if slot in state and state[slot] != request:
        raise Hold("Prior command differs; reconcile the retained request")
    state[slot] = request
    attempt = {"at": datetime.now(timezone.utc).isoformat(), "key": key, "status": "sending"}
    state.setdefault(_attempts(slot), []).append(attempt)
    _write_atomic(journal, state)
    try:
        response = client.post(path.lstrip("/"), content=json.dumps(payload, sort_keys=True).encode(), headers={
            "Content-Type": "application/json",
            "Idempotency-Key": key, "X-Correlation-ID": key,
            "X-Agent-Rationale": "Independent review of the submitted delivery",
        })
        attempt["status"] = response.status_code
    except httpx.RequestError:
        attempt["status"] = "response_unknown"
        raise
    finally:
        _write_atomic(journal, state)
    return _response(response)


def _check_receipt(result, state, body, status):
    task, assignment = result["task"], result["review_assignment"]
    candidate = state["candidate"]
    if (task["id"] != candidate["task_id"] or task["project_id"] != candidate["project_id"]
            or task["iteration_id"] != candidate["iteration_id"] or task["status"] != status
            or task["brief_revision"] != candidate["brief_revision"] or task["artifact_revision"] != candidate["artifact_revision"]
            or assignment["id"] != body["assignment_id"] or assignment["actor_id"] != state["reviewer_id"]
            or assignment["task_id"] != task["id"] or assignment["purpose"] != "verification"):
        raise Hold("WorkChord receipt does not confirm the expected assignment, task and revisions")
    commit_url = f"https://github.com/{candidate['repository']}/commit/{candidate['head']}"
    if not {candidate["pr_url"], commit_url} <= {row["url"] for row in task["external_links"]}:
        raise Hold("WorkChord receipt is missing the reviewed PR or source commit")
    if assignment.get("review_selection") != state["assignment"]["review_selection"]:
        raise Hold("WorkChord receipt identifies a different review selection")
    if status in {"closed", "active"}:
        if (assignment["state"] != "fulfilled" or task["version"] <= body["expected_task_version"]
                or assignment["task_version"] != task["version"]):
            raise Hold("WorkChord did not fulfill this verification assignment at the returned task version")
    if status == "closed" and (not task["accepted_at"] or task["is_accepted"] is not True or result.get("rework_assignment") is not None):
        raise Hold("WorkChord did not confirm an acceptance")
    if status == "active":
        rework = result["rework_assignment"]
        if (rework["task_id"] != task["id"] or rework["actor_id"] != body["rework_actor_id"]
                or rework["purpose"] != "execution" or rework["queue_class"] != "rework" or rework["state"] != "queued"):
            raise Hold("WorkChord did not confirm rework for the submitting worker")


def _client(candidate):
    origin = _endpoint(os.environ.get("WORKCHORD_BASE_URL", ""), os.environ.get("WORKCHORD_API_PREFIX"))
    key = os.environ.get("AGENT_API_KEY")
    if origin != candidate["instance"] or not key:
        raise Hold("Configure the scoped agent credential for the submitted WorkChord endpoint")
    return httpx.Client(base_url=origin + "/", timeout=20, headers={"X-Agent-API-Key": key})


def _capabilities(client):
    caps = _response(client.get("agent/capabilities"))
    actor = caps["actor"]
    if (caps["api_contract"] != "workchord-agent/v1" or actor["enabled"] is not True
            or actor["lifecycle_state"] != "active" or "github-reconciliation-v1" not in caps["features"]):
        raise Hold("An active WorkChord agent with GitHub reconciliation support is required")
    return caps


def _review_path(caps, *, require_server_approval):
    """Choose the review path from the live capability advertisement."""
    features = set(caps["features"])
    if require_server_approval and not features & SERVER_APPROVAL_FEATURES:
        raise Hold("WorkChord advertises no non-closing pre-merge approval this runner supports")
    if not REVIEW_FEATURES <= features:
        raise Hold("WorkChord does not advertise the verification features independent review needs")
    return SERVER_APPROVAL if MERGE_APPROVAL_FEATURE in features else VERDICT_AFTER_MERGE


def pre_merge_review(submission, review_journal, verification_assignments, timeline):
    """Return the reviewer's retained passing assessment of this exact open PR.

    The coordinator names the review journal in a merge authorization; the
    merge guard then binds the merge to this independent pre-merge approval.
    The journal is reviewer-written, so the reviewer and the assessed
    assignment are confirmed against the server's own verification
    assignments, read with the coordinator's credential.
    """
    candidate = _candidate(submission)
    state = load_json(review_journal, f"the reviewer journal of task {submission['task_id']}")
    approval = state.get("pre_merge_approval")
    packet = state.get("assessment")
    try:
        verdict = packet["verdict"]
        matches = (state["candidate"] == candidate
                   and state["submission_sha256"] == digest(submission["submission_readback"])
                   and isinstance(approval, dict) and approval["assessment_sha256"] == digest(packet)
                   and packet["candidate"] == candidate and packet["reviewer_id"] == state["reviewer_id"]
                   and type(state["reviewer_id"]) is int and state["reviewer_id"] != submission["actor_id"]
                   and verdict["verdict"] == "pass" and state.get("outcome") in (None, "accepted")
                   and state.get("review_path", VERDICT_AFTER_MERGE) in {VERDICT_AFTER_MERGE, SERVER_APPROVAL}
                   and approval["provider"]["state"] == "open" and approval["provider"]["matches"] is True
                   and approval["provider"]["head"] == submission["head"]
                   and approval["provider"]["target"] == submission["base"]
                   and all(entry["provider"]["matches"] for entry in state["observations"]))
    except (KeyError, TypeError):
        matches = False
    if not matches:
        raise Hold("Review journal lacks a passing pre-merge assessment of this exact submission")
    _confirm_assigned_reviewer(submission, state, verdict, verification_assignments(submission["task_id"]))
    if state.get("review_path") == SERVER_APPROVAL:
        _confirm_server_approval(submission, state, timeline(submission["task_id"]))
    return {"reviewer_id": state["reviewer_id"], "assessment_sha256": approval["assessment_sha256"],
            "assignment_id": verdict["assignment_id"]}


def _confirm_server_approval(submission, state, items):
    """Hold unless the task history holds WorkChord's own record of the journal's approval."""
    approval = state.get("server_approval")
    try:
        matching = [item for item in items if item["item_type"] == "task_event"
                    and item["title"] == "agent.verification_approval" and item["actor_id"] == state["reviewer_id"]
                    and item["payload"].get("approval_id") == approval["id"]]
        event, = matching
        recorded = event["payload"]
        confirmed = (recorded["assignment_id"] == approval["assignment_id"] == state["assignment"]["id"]
                     and recorded["verdict"] == "pass" and recorded["commit_sha"] == submission["head"]
                     and recorded["pr_url"] == state["candidate"]["pr_url"]
                     and recorded["reviewed_task_version"] == approval["reviewed_task_version"])
    except (KeyError, TypeError, ValueError):
        confirmed = False
    if not confirmed:
        raise Hold("WorkChord's task history does not confirm the journal's non-closing approval")


def _confirm_assigned_reviewer(submission, state, verdict, rows):
    """Hold unless WorkChord assigned this verification to the named, independent reviewer."""
    # WorkChord only assigns verification to verifier actors, so the server row
    # names the reviewer; the journal's own reviewer and profile fields are not trusted.
    assessed = [row for row in rows if row.get("id") == verdict["assignment_id"]]
    try:
        row, = assessed
        confirmed = (row["task_id"] == submission["task_id"] and row["purpose"] == "verification"
                     and row["actor_id"] == state["reviewer_id"] != submission["actor_id"]
                     and row["state"] in {"queued", "accepted"}
                     and row["task_version"] == verdict["expected_task_version"]
                     and row["task_version"] >= state["candidate"]["task_version"])
    except (KeyError, TypeError, ValueError):
        confirmed = False
    if not confirmed:
        raise Hold("WorkChord does not confirm the journal's reviewer as the live independent verifier of this task")


def review(args):
    submission = load_json(args.journal)
    candidate = _candidate(submission)
    if args.review_journal.resolve() == args.journal.resolve():
        raise Hold("Use a separate reviewer-owned journal")
    with _journal_lock(args.review_journal), _client(candidate) as client:
        caps = _capabilities(client)
        actor = caps["actor"]
        path = _review_path(caps, require_server_approval=args.require_server_approval)
        if (not {"verification:read", "verification:write", "assignments:read"} <= set(caps["scopes"])
                or actor["id"] == submission["actor_id"] or actor["role"] != "verifier"):
            raise Hold("Active independent reviewer authority is required")
        binding = {"candidate": candidate, "submission_sha256": digest(submission["submission_readback"]),
                   "reviewer_id": actor["id"], "reviewer_profile_id": actor.get("profile_id")}
        state = load_json(args.review_journal) if args.review_journal.exists() else {
            **binding, "observations": [], "api_contract": caps["api_contract"], "features": caps["features"],
            "server_version": caps["server_version"], "review_path": path,
        }
        if any(state[key] != value for key, value in binding.items()):
            raise Hold("Reviewer journal belongs to a different submission or reviewer")
        if state.get("approval_contract") or state.get("review_path", VERDICT_AFTER_MERGE) != path:
            raise Hold("Reviewer journal follows a different review path; reconcile it before resuming")
        return _reconcile(args, client, submission, actor, state, caps)


def _confirmed_delivery(client, candidate, observed, *, accepted):
    path = f"tasks/{candidate['task_id']}/github-reconciliation"
    view = _response(client.get(path))
    pull, = [row for row in view["pull_requests"] if row["url"] == candidate["pr_url"]]
    if (not observed["matches"] or observed["state"] != "merged"
            or view["task_id"] != candidate["task_id"] or view["task_status"] != ("closed" if accepted else "resolved")
            or view["accepted"] is not accepted or pull["merged"] is not True or pull["observation_error"]
            or pull["merge_commit_sha"] != observed["merge_commit_sha"] or pull["merged_at"] != observed["merged_at"]
            or pull["observed_head_sha"] != candidate["head"] or pull["target_branch"] != candidate["base"]
            or pull["submitted_sha"] != candidate["head"] or not pull["submissions"]
            or pull["submissions"][-1]["run_id"] != candidate["run_id"]):
        raise Hold("Current WorkChord reconciliation differs from the reviewed submission and provider merge")


def _current_status(client, submission, state):
    candidate = state["candidate"]
    if (candidate != _candidate(submission) or state["submission_sha256"] != digest(submission["submission_readback"])
            or state.get("approval_contract") or state.get("outcome") not in {"accepted", "rework_requested"}):
        raise Hold("A matching historical verdict receipt is required for current-state readback")
    accepted = state["outcome"] == "accepted"
    status = "closed" if accepted else "active"
    receipt = state["verdict_receipt"]
    _check_receipt(receipt, state, _verdict_body(state), status)
    path = f"tasks/{candidate['task_id']}"
    task = _response(client.get(path))
    if (task["id"] != candidate["task_id"] or task["project_id"] != candidate["project_id"]
            or task["iteration_id"] != candidate["iteration_id"] or task["version"] < receipt["task"]["version"]
            or task["status"] != status or task["displayed_state"] not in (None, status)
            or task["brief_revision"] != candidate["brief_revision"] or task["artifact_revision"] != candidate["artifact_revision"]
            or task["accepted_at"] != receipt["task"]["accepted_at"] or task["is_accepted"] is not accepted):
        raise Hold("Historical verdict retained. Its acceptance or rework state is no longer current")
    if accepted:
        observed = _observation(submission)
        if observed != state["verified_merge"]:
            raise Hold("Current GitHub delivery differs from the recorded acceptance")
        _confirmed_delivery(client, candidate, observed, accepted=True)
    else:
        rework = receipt["rework_assignment"]
        rows = _response(client.get("agent/assignments", params={
            "task_id": task["id"], "actor_id": rework["actor_id"], "purpose": "execution", "state": "queued",
        }))
        if task["version"] != receipt["task"]["version"] or not any(row["id"] == rework["id"] for row in rows):
            raise Hold("Task or queue ownership advanced after the recorded rework handoff")
    print(f"Current WorkChord outcome {state['outcome']} at task version {task['version']}")
    return 0


def review_status(args):
    submission = load_json(args.journal)
    with _client(_candidate(submission)) as client:
        caps = _capabilities(client)
        if caps["actor"]["role"] != "pm" or not {"tasks:read", "planning:read"}.intersection(caps["scopes"]):
            raise Hold("Use the project PM's read credential for review-status")
        return _current_status(client, submission, load_json(args.review_journal))


def _reconcile(args, client, submission, actor, state, caps):
    journal = args.review_journal
    packet = load_json(args.assessment) if args.assessment else state.get("assessment")
    if state.get("assessment") and state["assessment"] != packet:
        raise Hold("Preserve the recorded assessment; a new review needs a separate journal")
    body = _validate_assessment(packet, state["candidate"], actor, submission) if packet else None
    if state.get("outcome"):
        if not {"tasks:read", "planning:read"}.intersection(caps["scopes"]):
            raise Hold("Historical verdict retained. Run review-status in the project PM process for current state")
        return _current_status(client, submission, state)
    approving = body is None or body["verdict"] == "pass"
    observed = None
    if approving:
        observed = _observation(submission)
        if not state["observations"] or observed != state["observations"][-1]["provider"]:
            state["observations"].append({"at": datetime.now(timezone.utc).isoformat(), "provider": observed})
            _write_atomic(journal, state)
        if any(not entry["provider"]["matches"] for entry in state["observations"]):
            raise Hold("Provider head, target or PR identity changed; obtain a fresh submission and assessment")
    if not packet:
        raise Hold("Awaiting an independent assessment of the candidate in the review journal")
    if state.get("server_approval"):
        return _close_from_approval(args, client, submission, state, caps, observed)
    if approving and _in_flight(state, "approval_request"):
        # A lost response can precede the recorded approval. Replay the frozen command.
        if not args.authorize_verdict:
            raise Hold("Authorize replay of the retained approval command")
        result = _post_review(client, journal, state, VERDICT, state["approval_request"]["body"], slot="approval_request")
        return _record_server_approval(journal, state, result)
    if "request" in state and state["attempts"][-1]["status"] != 409:
        # A lost response can precede fulfillment. Replay the frozen command,
        # even though its assignment has now disappeared from the review queue.
        if approving and "provider_revision_versions" not in state:
            raise Hold("Prior verdict attempt predates server merge verification. Reconcile its receipt with the PM")
        payload = state["request"]["body"]
        if approving and (observed["state"] != "merged" or payload["evidence"]["verified_merge"] != observed):
            raise Hold("Provider delivery differs from the retained verdict request")
    else:
        original, current, context, versions, blocked = _check_assignment(client, submission, actor, body)
        if "original_assignment" in state and state["original_assignment"] != original:
            # Cancellation changes the assignment state and its update time.
            before = state["original_assignment"]
            if any(before[k] != original[k] for k in ("id", "task_version", "review_selection", *_assignment_identity(original))):
                raise Hold("The original verification identity or evidence changed")
        if "original_assignment" not in state:
            state["original_assignment"] = original
            state.setdefault("assessment", packet)
            state.setdefault("assessed_at", datetime.now(timezone.utc).isoformat())
            _write_atomic(journal, state)
        if approving and observed["state"] == "open" and "pre_merge_approval" not in state:
            # The server checked this assessment's fence and reviewer independence
            # above; the merge guard can now bind a merge to it.
            state["pre_merge_approval"] = {"at": datetime.now(timezone.utc).isoformat(), "provider": observed,
                                           "assessment_sha256": digest(packet)}
            _write_atomic(journal, state)
        if approving and observed["state"] == "open" and state.get("review_path") == SERVER_APPROVAL:
            if blocked or current["task_version"] != context["task"]["version"]:
                raise Hold("Verification is blocked; reconcile the assignment with the PM before approving")
            if not args.authorize_verdict:
                raise Hold("Assessment retained; authorize WorkChord's non-closing approval of the open PR")
            payload = _verdict_payload(body, state, current, None)
            if "approval_request" in state and payload != state["approval_request"]["body"]:
                state.setdefault("refused_requests", []).append(state.pop("approval_request"))
            state.update(assignment=current, provider_revision_versions=versions)
            result = _post_review(client, journal, state, VERDICT, payload, slot="approval_request")
            return _record_server_approval(journal, state, result)
        if approving and observed["state"] != "merged":
            ready = " and approved for merge" if observed["state"] == "open" else ""
            raise Hold(f"Assessment retained{ready}; acceptance waits for the verified merge "
                       f"(provider reports {observed['state']})")
        if approving:
            _check_server_merge(context, submission, observed)
        if blocked or current["task_version"] != context["task"]["version"]:
            raise Hold("Verification is blocked. For a provider-only stale queued assignment, run review-renew as PM")
        if not args.authorize_verdict:
            raise Hold("Assessment retained; authorize the verdict against the current verification fence")
        payload = _verdict_payload(body, state, current, observed if approving else None)
        if "request" in state and payload != state["request"]["body"]:
            state.setdefault("refused_requests", []).append(state.pop("request"))
        state.update(assignment=current, provider_revision_versions=versions)
    if not args.authorize_verdict:
        raise Hold("Authorize replay of the retained verdict command")
    result = _post_review(client, journal, state, VERDICT, payload)
    _check_receipt(result, state, payload, "closed" if approving else "active")
    state.update(verdict_receipt=result, outcome="accepted" if approving else "rework_requested")
    if approving:
        state["verified_merge"] = observed
    _write_atomic(journal, state)
    if not {"tasks:read", "planning:read"}.intersection(caps["scopes"]):
        raise Hold("WorkChord verdict receipt retained. Run review-status in the PM process to confirm current state")
    return _current_status(client, submission, state)


def _verdict_body(state):
    """The verdict command whose assignment and fence a receipt must confirm."""
    return (state.get("request") or state["approval_request"])["body"]


def _verdict_payload(body, state, current, observed):
    evidence = {**body["evidence"], "reviewed_delivery": state["candidate"]}
    if observed is not None:
        evidence["verified_merge"] = observed
    payload = {**body, "expected_task_version": current["task_version"], "assignment_id": current["id"], "evidence": evidence}
    if body["verdict"] == "pass" and current.get("review_selection"):
        payload["reviewed_candidate_digest"] = current["review_selection"]["candidate"]["digest"]
    AgentReviewVerdict.model_validate(payload)
    return payload


_APPROVAL_IDENTITY = ("id", "task_id", "assignment_id", "actor_id", "reviewed_task_version", "brief_revision",
                      "artifact_revision", "run_id", "commit_sha", "pr_url")


def _record_server_approval(journal, state, result):
    """Keep WorkChord's non-closing approval receipt for the exact assessed candidate."""
    approval = result.get("merge_approval")
    payload = state["approval_request"]["body"]
    candidate = state["candidate"]
    if approval is None:
        state["unexpected_receipt"] = result
        _write_atomic(journal, state)
        raise Hold("WorkChord did not record a non-closing approval for the open PR; reconcile the receipt with the PM")
    _check_receipt(result, state, payload, "resolved")
    if (approval["state"] != "pending" or approval["assignment_id"] != payload["assignment_id"]
            or approval["actor_id"] != state["reviewer_id"] or approval["task_id"] != candidate["task_id"]
            or approval["reviewed_task_version"] != payload["expected_task_version"]
            or approval["brief_revision"] != candidate["brief_revision"]
            or approval["artifact_revision"] != candidate["artifact_revision"]
            or approval["commit_sha"] != candidate["head"] or approval["pr_url"] != candidate["pr_url"]
            or approval["run_id"] not in (None, candidate["run_id"]) or result["task"]["is_accepted"]
            or result["review_assignment"]["state"] not in {"queued", "accepted"}):
        raise Hold("WorkChord's approval receipt does not match the assessed candidate; reconcile with the PM")
    state["server_approval"] = approval
    _write_atomic(journal, state)
    raise Hold(f"WorkChord recorded non-closing approval {approval['id']} of the open PR; "
               "resume after the verified merge to close the task from it")


def _close_from_approval(args, client, submission, state, caps, observed):
    """Close the task once from WorkChord's approval after the verified merge of the same candidate."""
    journal = args.review_journal
    approval = state["server_approval"]
    if observed is None or observed["state"] != "merged":
        state_name = observed["state"] if observed else "unknown"
        raise Hold(f"WorkChord approval {approval['id']} waits for the verified merge (provider reports {state_name})")
    if not _in_flight(state, "close_request"):
        receipt = _response(client.get(f"agent/me/reviews/{approval['assignment_id']}/merge-approval"))
        if any(receipt.get(key) != approval[key] for key in _APPROVAL_IDENTITY):
            raise Hold("WorkChord's current approval differs from the recorded one; reconcile with the PM")
        if receipt["state"] == "stale":
            raise Hold(f"WorkChord approval is stale ({', '.join(receipt['stale_reasons'])}); "
                       "review the current submission in a new journal")
        if receipt["state"] != "pending" or receipt["close_ready"] is not True:
            reason = (receipt.get("merge_hold") or {}).get("reason") or receipt["state"]
            raise Hold(f"WorkChord has not verified the merge ({reason}); the PM can run GitHub catch-up")
        if not args.authorize_verdict:
            raise Hold("WorkChord approval is ready; authorize closing the task from it")
    elif not args.authorize_verdict:
        raise Hold("Authorize replay of the retained close command")
    payload = {"assignment_id": approval["assignment_id"], "approval_id": approval["id"]}
    result = _post_review(client, journal, state, MERGE_CLOSE, payload, slot="close_request")
    closed = result["merge_approval"]
    _check_receipt(result, state, state["approval_request"]["body"], "closed")
    if (any(closed.get(key) != approval[key] for key in _APPROVAL_IDENTITY) or closed["state"] != "closed"
            or closed["closed_task_version"] != result["task"]["version"]):
        raise Hold("WorkChord's close receipt does not confirm this approval; reconcile with the PM")
    state.update(verdict_receipt=result, outcome="accepted", verified_merge=observed)
    _write_atomic(journal, state)
    if not {"tasks:read", "planning:read"}.intersection(caps["scopes"]):
        raise Hold("WorkChord close receipt retained. Run review-status in the PM process to confirm current state")
    return _current_status(client, submission, state)


def _pm_command(client, method, path, payload, binding):
    key = "iteration-fence-" + digest([binding, path, payload])
    return _response(client.request(method, path, json=payload, headers={
        "Idempotency-Key": key, "X-Correlation-ID": key, "X-Agent-Rationale": "Renew verification of the same submitted candidate",
    }))


def renew_verification(args):
    submission = load_json(args.journal)
    candidate = _candidate(submission)
    state = load_json(args.review_journal)
    if (state["candidate"] != candidate or state["submission_sha256"] != digest(submission["submission_readback"])
            or state.get("outcome") or state.get("approval_contract")
            or state.get("server_approval") or _in_flight(state, "approval_request")
            or ("request" in state and state["attempts"][-1]["status"] != 409)):
        raise Hold("Reconcile the existing verdict or mismatched review journal before renewing ownership")
    with _client(candidate) as client:
        caps = _capabilities(client)
        if (caps["actor"]["role"] != "pm" or not {"assignments:write", "planning:read"} <= set(caps["scopes"])
                or not RENEW_FEATURES <= set(caps["features"])):
            raise Hold("PM assignment authority is required to renew verification")
        old = state["original_assignment"]
        roster = _response(client.get("agent/actors"))
        reviewer, = [a for a in roster if a["id"] == state["reviewer_id"]]
        body = _validate_assessment(state["assessment"], candidate, reviewer, submission)
        if (reviewer["role"] != "verifier" or reviewer["enabled"] is not True or reviewer["lifecycle_state"] != "active"
                or reviewer["profile_id"] != state["reviewer_profile_id"]
                or old["id"] != body["assignment_id"] or old["actor_id"] != reviewer["id"]
                or old["purpose"] != "verification" or old["task_id"] != candidate["task_id"]
                or old["task_version"] != body["expected_task_version"]):
            raise Hold("Renewal requires the original independent reviewer and exact assessment")
        observed = _observation(submission)
        if (not observed["matches"] or (body["verdict"] == "pass" and observed["state"] != "merged")
                or any(not entry["provider"]["matches"] for entry in state["observations"])):
            raise Hold("Renewal requires the reviewed candidate and a confirmed merge for a passing verdict")
        context = _response(client.get(f"agent/tasks/{candidate['task_id']}/context", params={"assignment_id": old["id"]}))
        prior = context["assignment"]
        if (not _same_review(old, prior) or prior["review_selection"] != old["review_selection"]
                or prior["id"] != old["id"] or prior["task_version"] != old["task_version"]):
            raise Hold("Original verification ownership changed")
        # Carry forward the server's current scheduling and routing fields.
        old = prior
        versions = _provider_revisions(submission, context)
        if body["verdict"] == "pass":
            _check_server_merge(context, submission, observed)
            _confirmed_delivery(client, candidate, observed, accepted=False)
        if not versions:
            raise Hold("The original verification fence is current")
        if old["model_binding_id"] or caps["model_aware_routing"]["effective_mode"] == "enforced":
            raise Hold("PM must renew through the project's model-aware routing preview for this reviewer")
        # The cancellation reason identifies this operation if its response was lost.
        binding = digest([candidate, state["assessment"], caps["actor"]["id"]])
        reason = f"Renew verification of the same submitted candidate ({binding})"
        if prior["state"] == "cancelled" and prior["reason"] == reason:
            rows = _response(client.get("agent/assignments", params={
                "task_id": candidate["task_id"], "purpose": "verification", "state": "queued",
            }))
            if rows:
                prior, = rows
                if prior["reason"] != reason or prior["id"] <= old["id"] or not _same_review(old, prior):
                    raise Hold("Another queued verification assignment now owns this task")
                if prior["task_version"] == context["task"]["version"]:
                    print(f"Verification assignment {prior['id']} is current at task version {prior['task_version']}")
                    return 0
        selection = old.get("review_selection") or {}
        payload = {key: old[key] for key in ("task_id", "actor_id", "purpose", "reviewer_profile_id", "team_member_id",
                                             "queue_class", "queue_rank", "not_before", "routing_snapshot")}
        payload.update(expected_task_version=context["task"]["version"], reason=reason)
        if selection:
            payload["review_binding_id"] = selection["reviewer"]["binding_id"]
            if selection.get("review_evidence"):
                payload["review_evidence_id"] = selection["review_evidence"]["id"]
        AgentTaskAssignmentCreate.model_validate(payload)
        target_id = prior["id"]
        if prior["state"] == "queued" and prior["task_version"] < context["task"]["version"]:
            prior = _pm_command(client, "PATCH", f"agent/assignments/{target_id}", {
                "state": "cancelled", "expected_queue_revision": reviewer["queue_revision"], "reason": reason,
            }, binding)
        if prior["state"] != "cancelled" or prior["reason"] != reason or prior["id"] != target_id:
            raise Hold("Only this operation's cancelled verification assignment can be renewed")
        new = _pm_command(client, "POST", "agent/assignments", payload, binding)
        exact = _response(client.get(f"agent/tasks/{candidate['task_id']}/context", params={"assignment_id": new["id"]}))
        if (exact["assignment"] != new or exact["task"]["version"] != new["task_version"]
                or new["state"] != "queued" or new["id"] <= target_id or new["task_version"] != context["task"]["version"]
                or not _same_review(new, old)):
            raise Hold("Replacement fence requires PM reconciliation before review")
        print(f"Verification assignment {new['id']} at task version {new['task_version']}. Resume as the assigned reviewer")
        return 0
