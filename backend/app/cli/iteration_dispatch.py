"""Reconcile assigned WorkChord queues into local, fenced host handoffs."""

from __future__ import annotations

from contextlib import ExitStack
from datetime import date, datetime
from functools import partial
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from urllib.parse import urlencode
import re
import subprocess

import httpx

from app.schemas.agent import AgentWorkBeginResponse
from app.cli import iteration_publish as publication
from app.cli.iteration_ci import Hold, digest, load_json, write_json_atomic
from app.cli.iteration_profiles import (
    WORKER_ROLE_FEATURES, WORKER_ROLE_SCOPES, _binding, _service_origin, load_profiles,
)
from app.services.work_metrics import working_today


LANE_ERRORS = (Hold, httpx.HTTPError, OSError, subprocess.SubprocessError, AttributeError, KeyError, TypeError, ValueError)
# Supplier limits WorkChord refuses work for: a used-up weekly quota (until its reset), or an API
# agent's cost total or allocation. Each holds the lane for the PM, who raises the limit or waits.
SUPPLIER_LIMIT_HOLDS = ("supplier_quota_exhausted", "supplier_cost_limit_reached", "agent_cost_allocation_reached",
                        "agent_cost_allocation_missing")
# What the recorded supplier evidence asks for when it allows no start: the lane's hold, who acts next and how.
_REPORT = ("Take a live reading of the agent's subscription and record it with quota-check --report, or have an "
           "admin enter the observed usage in Quotas. Then dispatch again.")
SUPPLIER_EVIDENCE_HOLDS = {
    "report_reading": ("supplier_reading_required", "worker", _REPORT),
    "wait_for_reset": ("supplier_quota_exhausted", "pm",
                       "Wait until the observation's expires_at, then record a new reading, or plan the work on "
                       "another supplier. If the live weekly figure is lower, record it with quota-check --report: "
                       "that ends the hold, unless the supplier reset the week early."),
    "wait_for_session": ("supplier_session_limited", "worker",
                         "Wait until the session limit ends, then record a new reading and dispatch again."),
    "link_account": ("supplier_source_unavailable", "operator",
                     "Correct the agent's supplier account, window scope, model binding or free local approval in "
                     "WorkChord."),
    "review_cost_limit": ("supplier_cost_limit_reached", "pm",
                          "Have an admin review the account's cost total and the agent's allocation in Quotas."),
}
HANDOFF_FIELDS = ("begin", "actor_id", "slot", "profile_id", "reviewer_profile_id", "task_id", "task_version",
                  "queue_class", "queue_rank", "catalog_key", "model_alias", "source", "predecessor_versions")


def add_arguments(commands):
    command = commands.add_parser("dispatch", help="Reconcile assigned work into host runtime reservations")
    command.add_argument("--repository-root", type=Path, default=Path.cwd())
    command.add_argument("--instance-profile", type=Path, required=True)
    command.add_argument("--host-profile", type=Path, required=True)
    command.add_argument("--consume", metavar="HANDOFF_ID",
                         help="Revalidate an issued reservation and perform its worker atomic begin")
    command.add_argument("--prepare-stacks", action="store_true",
                         help="Create local, untracked task branches for approved stack reservations")


def _secret(instance, ref):
    key = os.environ.get(instance["secret_refs"][ref])
    if not key:
        raise Hold("dispatch_credential_unavailable")
    return key


def _positive(value):
    return type(value) is int and value > 0


def _sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
        raise Hold("provider_revision_unavailable")
    return value


def _capacity(read, task, profile, now, project_day):
    member = task["assignee"]["id"]

    def projection(day):
        return read(f"/team-member-profiles/{profile}/capacity?start={day}&end={day}")

    cap = projection(project_day)
    if not cap["timezone"]:
        raise Hold("capacity_calendar_unavailable")
    today = working_today(cap["timezone"], now)
    if today != project_day:
        cap = projection(today)
    if (cap["profile_id"] != profile or cap["calendar_uncertain"] is not False
            or cap["missing_calendar_years"] or cap["has_uncovered_commitments"] is not False):
        raise Hold("capacity_calendar_unavailable")
    rows = [r for r in cap["allocations"] if r["member_id"] == member and r["iteration_id"] == task["iteration_id"]]
    if len(rows) != 1 or len(cap["days"]) != 1 or cap["days"][0]["date"] != today.isoformat():
        raise Hold("capacity_row_unavailable")
    row, day = rows[0], cap["days"][0]
    if cap.get("capacity_basis") == "supplier_quota":
        # A row that plans by supplier quota: its days are layout only, so the shared-profile day checks
        # do not hold it. Its supplier quota does: none left for its model means no new work.
        quota = cap.get("supplier_quota") or {}
        hours = quota.get("available_hours")
        if quota.get("status") == "available" and hours is not None and float(hours) <= 0:
            raise Hold("supplier_quota_exhausted")
        return {"member_id": member, "date": str(today), "capacity_basis": "supplier_quota",
                "account_key": quota.get("account_key"), "catalog_key": quota.get("catalog_key"),
                "available_hours": None if hours is None else float(hours)}
    if day["has_unknown_commitment"] is not False:
        raise Hold("capacity_commitment_unknown")
    overrides = [r for r in read(f"/team-members/{member}/capacity-adjustments")
                 if r["active"] and r["start_date"] <= today.isoformat() <= r["end_date"]]
    if len(overrides) > 1 or any(r["team_member_id"] != member for r in overrides):
        raise Hold("capacity_adjustment_ambiguous")
    percent = (overrides[0] if overrides else row)["availability_percent"]
    allocated = day["available_hours"] * percent / 100
    available = allocated * (1 - row["operational_utilization"] / 100) * row["professionalism_coefficient"]
    productive, committed = day["productive_hours"], day["committed_effort_hours"]
    if not all(math.isfinite(v) for v in (available, productive, committed, day["overallocated_hours"])):
        raise Hold("capacity_unavailable")
    if day["overallocated_hours"] > 0:
        raise Hold("shared_capacity_overallocated")
    if committed > productive:
        # Saved commitments, not allocations, exceed the day: name who, when, where and which tasks.
        overflow = cap.get("committed_overflow") or {}
        hold = Hold("committed_capacity_exceeded")
        hold.details = {
            "profile_id": profile, "profile_name": overflow.get("profile_name"),
            "dates": overflow.get("dates") or [today.isoformat()],
            "committed_effort_hours": committed, "productive_hours": productive,
            "iterations": overflow.get("iterations")
            or [{"iteration_id": r["iteration_id"]} for r in cap["allocations"]],
            "tasks": overflow.get("tasks", []),
            **({"hidden_task_count": overflow["hidden_task_count"]} if overflow.get("hidden_task_count") else {}),
            **({"hidden_iteration_count": overflow["hidden_iteration_count"]}
               if overflow.get("hidden_iteration_count") else {}),
        }
        raise hold
    baseline = (task.get("baseline_start_date") and task.get("baseline_end_date")
                and task["baseline_start_date"] <= today.isoformat() <= task["baseline_end_date"])
    if available <= 0 or productive <= 0 or (committed == productive and not baseline):
        raise Hold("capacity_occupied")
    return {"member_id": member, "date": str(today), "row_productive_hours": round(available, 4),
            "profile_productive_hours": productive, "committed_effort_hours": committed}


def _supplier_start(read, row):
    """Hold the lane unless its agent's own supplier evidence, for its model, allows a start now."""
    query = urlencode({"actor_id": row["actor_id"], "catalog_key": row["catalog_key"]})
    agents = read(f"/supplier-capacity?{query}")["agents"]
    if len(agents) != 1 or (agents[0]["actor_id"], agents[0]["catalog_key"]) != (row["actor_id"], row["catalog_key"]):
        raise Hold("supplier_capacity_unavailable")
    seen = agents[0].get("observation") or {}
    # The age is left out: the journal records a lane again only when something changed.
    row["quota_observation"] = {key: value for key, value in seen.items() if key != "age_seconds"}
    if seen.get("state") in ("current", "not_applicable"):
        return
    code, row["next_owner"], row["corrective_action"] = SUPPLIER_EVIDENCE_HOLDS.get(seen.get("next_action"), (
        "supplier_observation_unavailable", "operator",
        "Check that the server returns a quota observation and that the dispatch reader may read supplier capacity."))
    raise Hold(seen["reason"] if seen.get("reason") in SUPPLIER_LIMIT_HOLDS else code)


def _submitted_review(read, current, approval, instance, review_root, repository_root):
    """Join the operator-retained assessment to its assigned reviewer and submitted artifact."""
    pred = current["id"]
    after = 0
    candidate = None
    while True:
        page = read(f"/tasks/{pred}/progress/history?limit=20&after_id={after}")
        for item in page["items"]:
            if (item["original_task_id"], item["artifact_revision"], item["brief_revision"]) == (
                    pred, current["artifact_revision"], current["brief_revision"]):
                candidate = item["payload"].get("candidate")
        if not page["has_more"]:
            break
        cursor = page["next_after_id"]
        if not _positive(cursor) or cursor <= after:
            raise Hold("stack_submission_unavailable")
        after = cursor

    prefix = "https://github.com/" + approval["repository"]
    pr_url = f"{prefix}/pull/{approval['pr_number']}"
    commit_url = f"{prefix}/commit/{approval['head']}"
    if (not candidate or candidate.get("pr_url") != pr_url or candidate.get("commit_url") != commit_url
            or not _positive(candidate.get("run_id")) or not _positive(candidate.get("assignment_id"))):
        raise Hold("stack_submission_changed")
    run = read(f"/agent/runs/{candidate['run_id']}")
    if (run["id"], run["task_id"], run["assignment_id"], run["actor_id"], run["status"], run["pr_url"],
            run["commit_url"]) != (candidate["run_id"], pred, candidate["assignment_id"],
                                   approval["worker_actor_id"], "succeeded", pr_url, commit_url):
        raise Hold("stack_submission_changed")

    path = (review_root / approval["independent_review"]).resolve()
    if not path.is_relative_to(review_root) or path.is_relative_to(repository_root):
        raise Hold("stack_review_unavailable")
    try:
        raw = path.read_bytes()
        assessment = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise Hold("stack_review_unavailable") from exc
    expected = {"instance": instance, "repository": approval["repository"], "branch": approval["branch"],
                "base": approval["base"], "base_head": approval["base_head"], "task_id": pred, "task_version": current["version"], "brief_revision": current["brief_revision"],
                "artifact_revision": current["artifact_revision"], "run_id": run["id"], "pr_url": pr_url,
                "commit_url": commit_url, "worker_actor_id": run["actor_id"],
                "reviewer_actor_id": approval["reviewer_actor_id"], "verdict": "accept"}
    if (sha256(raw).hexdigest() != approval.get("independent_review_sha256")
            or any(assessment.get(k) != v for k, v in expected.items())):
        raise Hold("stack_review_changed")
    query = {"task_id": pred, "purpose": "verification", "actor_id": approval["reviewer_actor_id"],
             "limit": 100}
    states = {"fulfilled"} if current["status"] == "closed" else {"queued", "accepted"}
    cursors = set()
    while True:
        page = read("/agent/assignments/page?" + urlencode(query))
        if any(r["id"] == assessment.get("review_assignment_id") and r["task_id"] == pred
               and r["purpose"] == "verification" and r["actor_id"] == approval["reviewer_actor_id"]
               and r["state"] in states and r["task_version"] == current["version"]
               and (r.get("actor") or {}).get("role") == "verifier" for r in page["items"]):
            break
        cursor = page["next_cursor"]
        if not page["has_more"] or not cursor or cursor in cursors:
            raise Hold("stack_reviewer_changed")
        cursors.add(cursor)
        query["cursor"] = cursor
    return {"run_id": run["id"], "review_assignment_id": assessment["review_assignment_id"],
            "independent_review_sha256": approval["independent_review_sha256"]}


def _source(read, provider, scope, dependencies, approval, *, review_root, repository_root, merges=None):
    repo, base = scope["repository"], scope["base"]
    base_head = _sha(provider.current_base(repo, base))
    if merges is not None:
        # Start from the target itself, and only once it contains every verified merge.
        for merge in merges:
            if not provider.target_contains(repo, merge["merge_commit"], base_head):
                raise Hold("prerequisite_merge_not_in_target")
        return {"branch": base, "head": base_head, "prerequisite_merges": merges}
    if approval is None:
        return {"branch": base, "head": base_head}
    pred = approval["predecessor_id"]
    predecessor = dependencies.get(pred)
    if (not predecessor or predecessor["status"] not in {"resolved", "closed"}
            or predecessor["version"] != approval["predecessor_version"]):
        raise Hold("stack_predecessor_changed")
    current = read(f"/tasks/{pred}")
    if (current["id"] != pred or current["version"] != approval["predecessor_version"]
            or current["status"] not in {"resolved", "closed"} or current.get("canceled_at")
            or current["is_implemented"] is not True or (current["status"] == "closed" and not current["is_accepted"])):
        raise Hold("stack_predecessor_changed")
    if (approval["base"] != base or approval["base_head"] != base_head or approval["repository"] != repo
            or approval["verdict"] != "accept"
            or not _positive(approval["reviewer_actor_id"]) or not _positive(approval["worker_actor_id"])
            or approval["worker_actor_id"] == approval["reviewer_actor_id"] or not approval["independent_review"].strip()):
        raise Hold("stack_review_or_target_changed")
    number, head = approval["pr_number"], _sha(approval["head"])
    if not _positive(number):
        raise Hold("stack_pr_unavailable")
    reviewed = _submitted_review(read, current, approval, scope["instance"], review_root, repository_root)
    pr = provider.pull_request_for_merge(repo, number)
    if pr["number"] != number or provider.current_base(repo, approval["branch"]) != head:
        raise Hold("stack_provider_candidate_changed")
    try:
        publication._validate_provider_candidate(pr, approval, mode="either")
    except Hold as exc:
        raise Hold("stack_provider_candidate_changed") from exc
    if not provider.target_contains(repo, base_head, head):
        raise Hold("stack_base_not_in_reviewed_head")
    return {"branch": approval["branch"], "head": head, "predecessor_id": pred,
            "predecessor_version": current["version"], "pr_number": number, "base": base,
            "base_head": base_head, "approval_sha256": digest(approval), **reviewed}


def _source_checkout(root, remote, state_root, row, provider, repo):
    """Recover only our deterministic checkout of this exact reservation."""
    source = row["source"]
    token = digest({k: row[k] for k in ("task_id", "assignment_id", "source")})[:20]
    branch = f"work-{row['task_id']}-{token}"
    path = state_root / "checkouts" / branch
    if not path.exists():
        # A fresh host may only have the target branch. Fetch the reviewed ref
        # without moving any local branch, then materialize the immutable SHA.
        present = subprocess.run(["git", "cat-file", "-e", f"{source['head']}^{{commit}}"],
                                 cwd=root, capture_output=True, timeout=15)
        if present.returncode:
            publication._git(root, "fetch", "--no-tags", "--no-write-fetch-head", remote, f"refs/heads/{source['branch']}")
        if (provider.current_base(repo, source["branch"]) != source["head"]
                or provider.current_base(repo, source["base"]) != source["base_head"]):
            raise Hold("stack_provider_candidate_changed")
        path.parent.mkdir(parents=True, exist_ok=True)
        publication._git(root, "worktree", "add", "--no-track", "-b", branch, str(path), source["head"])
    if (publication._git(path, "rev-parse", "--show-toplevel") != str(path)
            or publication._git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
            != publication._git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
            or publication._git(path, "branch", "--show-current") != branch
            or publication._git(path, "rev-parse", "HEAD") != source["head"]
            or publication._git(path, "status", "-sb") != f"## {branch}"
            or publication._git(path, "for-each-ref", "--format=%(upstream)", f"refs/heads/{branch}")
            or any(publication._config_values(path, f"branch.{branch}.{key}") for key in ("remote", "merge"))):
        raise Hold("stack_checkout_requires_reconciliation")
    return {"path": str(path), "branch": branch, "upstream": None}


def _runtime_slots(host, cwd, secret_names):
    argv = host.get("dispatch", {}).get("slots_argv")
    if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) and arg for arg in argv):
        return {}
    try:
        env = {k: os.environ[k] for k in ("PATH", "HOME") if k in os.environ and k not in secret_names}
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, check=True, timeout=15)
        slots = json.loads(result.stdout)["slots"]
        if not isinstance(slots, list) or any(not isinstance(s["id"], str) or not s["id"]
                or s["state"] not in {"free", "busy", "paused", "unavailable"} for s in slots):
            raise ValueError
        if len({s["id"] for s in slots}) != len(slots):
            raise ValueError
        return {s["id"]: s for s in slots}
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError):
        return {}


def _slot_hold(row, slots):
    slot = slots.get(row["slot"])
    if not slot or slot["state"] != "free":
        return "runtime_" + (slot["state"] if slot else "unavailable")
    if (not isinstance(slot.get("actor_ids"), list) or row["actor_id"] not in slot["actor_ids"] or slot.get("catalog_key") != row["catalog_key"]
            or slot.get("model_alias") != row["model_alias"]):
        return "runtime_binding_incompatible"
    return None


def _check_model(read, row, lane, caps, roster_actor, task, assignment):
    catalog, alias = lane["catalog_key"], lane["model_alias"]
    routing = (task.get("brief") or {}).get("routing")
    if not routing:
        raise Hold("task_routing_unavailable")
    bound = assignment.get("model_binding_id") is not None
    rung = routing["first_rung"]
    if (routing.get("reviewer") or {}).get("profile_id") not in (None, row["reviewer_profile_id"]):
        raise Hold("reviewer_profile_mismatch")
    snapshot = assignment["routing_snapshot"]
    rework = snapshot.get("supervised_rework")
    mode = caps.get("model_aware_routing", {}).get("effective_mode")
    if rework and mode in {"off", "shadow"} and assignment["queue_class"] == "rework":
        original = rework["worker_binding"]
        if (rework["rework_assignment_id"] != assignment["id"] or rework["reviewer_profile_id"] != row["reviewer_profile_id"]
                or snapshot["supervised_actor_id"] != row["actor_id"] or original["catalog_key"] != catalog
                or original["configured_model_alias"] != alias):
            raise Hold("supervised_rework_binding_changed")
        rung = next((r for r in [rung, *routing["escalation"]] if r and r["catalog_key"] == catalog), None)
    elif bound:
        if mode != "enforced" or "model-aware-routing-v1" not in caps["features"]:
            raise Hold("model_binding_changed")
        binding = read(f"/agent/model-bindings/{assignment['model_binding_id']}")
        model = binding["model_catalog"]
        if (not model
                or binding["enabled"] is not True or model["enabled"] is not True
                or binding["actor_id"] != row["actor_id"] or binding["id"] != assignment["model_binding_id"]
                or binding["revision"] != assignment["model_binding_revision"]
                or snapshot["schema_version"] != "routing-decision-snapshot-v1"
                or snapshot["model_catalog_id"] != model["id"] or snapshot["model_catalog_revision"] != model["revision"]
                or model["key"] != catalog or model["configured_model_alias"] != alias or model["publisher_key"] != "openai"
                or snapshot["model_binding_id"] != assignment["model_binding_id"]
                or snapshot["model_binding_revision"] != assignment["model_binding_revision"]
                or snapshot["actor_id"] != row["actor_id"] or snapshot["model_catalog_key"] != catalog
                or snapshot["configured_model_alias"] != alias):
            raise Hold("model_binding_changed")
        rung = next((r for r in [rung, *routing["escalation"]] if r and r["catalog_key"] == catalog), None)
        row.update(model_binding_id=assignment["model_binding_id"], model_binding_revision=assignment["model_binding_revision"])
    if (not rung or (rung["publisher_key"], rung["catalog_key"], rung["configured_model_alias"]) != ("openai", catalog, alias)
            or not alias.startswith("gpt-") or not _binding(roster_actor, catalog, alias)):
        raise Hold("runtime_binding_incompatible")
    row.update(catalog_key=catalog, model_alias=alias)


def _dependencies(read, task, context):
    dependencies = {dep["task_id"]: dep for dep in context["dependencies"]}
    if set(task["dependencies"]) != set(dependencies) or any(d["status"] not in {"resolved", "closed"} for d in dependencies.values()):
        raise Hold("ordinary_prerequisite_unavailable")
    edges = read(f"/tasks/{task['id']}/delivery-dependencies")
    if not isinstance(edges, list):
        raise Hold("delivery_prerequisite_unavailable")
    for edge in edges:
        if edge["ready"] is not True:
            raise Hold(edge.get("reason") or "delivery_prerequisite_unavailable")
        if target := edge["target_branch"]:
            merge = edge["merge"]
            if merge["verified"] is not True or merge["target_branch"] != target or merge["state"] != "merged_on_target":
                raise Hold("prerequisite_merge_not_observed")
    return dependencies


def _merge_policy(read, policy, scope, provider):
    """Return the strict prerequisite policy that applies, or None for the ordinary rule.

    The instance profile can require it. A server that does not report the
    iteration policy cannot decide merges, so prerequisites hold there.
    """
    required = policy.get("require_merged_prerequisites", False)
    if type(required) is not bool:
        raise Hold("Set dispatch.require_merged_prerequisites to a TOML boolean")
    iteration = read(f"/iterations/{scope['iteration_id']}")
    enforced = iteration.get("require_merged_prerequisites") is True
    if not required and not enforced:
        return None
    unavailable = None
    if iteration.get("id") != scope["iteration_id"] or not enforced:
        unavailable = "merge_prerequisite_decision_unavailable"
    elif (iteration.get("prerequisite_repository") or "").casefold() != scope["repository"].casefold():
        unavailable = "prerequisite_repository_mismatch"
    return {"repository": scope["repository"], "branch": scope["base"], "unavailable": unavailable,
            "provider": provider}


def _merge_decision(edges, merge_policy, row):
    """Accept the server's prerequisite decision only with verified merges into the selected target."""
    if not isinstance(edges, list):
        raise Hold("delivery_prerequisite_unavailable")
    if merge_policy["unavailable"] and edges:
        row["next_owner"] = "pm"
        raise Hold(merge_policy["unavailable"])
    held = [edge for edge in edges if edge.get("ready") is not True]
    if held:
        row["delivery_holds"] = held
        row["next_owner"] = (held[0].get("hold") or {}).get("next_owner") or "pm"
        raise Hold(held[0].get("reason") or "delivery_prerequisite_unavailable")
    merges = []
    for edge in edges:
        if edge.get("kind") == "task" and edge.get("evidence_kind") == "non_pr":
            continue
        merge = edge.get("merge") or {}
        reason = None
        if (edge.get("kind") != "task" or edge.get("evidence_kind") != "provider_merge"
                or merge.get("verified") is not True or merge.get("state") != "merged_on_target"):
            reason = "prerequisite_merge_not_observed"
        elif edge.get("target_branch") != merge_policy["branch"] or merge.get("target_branch") != merge_policy["branch"]:
            reason = "prerequisite_merge_wrong_branch"
        elif (not isinstance(merge.get("repository"), str)
              or merge["repository"].casefold() != merge_policy["repository"].casefold()):
            reason = "prerequisite_repository_mismatch"
        if reason:
            row["delivery_holds"] = [{**edge, "dispatch_reason": reason}]
            row["next_owner"] = "pm"
            raise Hold(reason)
        merges.append({"task_id": edge["target_id"], "pr_url": merge.get("pr_url"),
                       "head": _sha(merge.get("head_sha")), "merge_commit": _sha(merge.get("merge_commit_sha"))})
    return sorted(merges, key=lambda m: (m["task_id"], m["merge_commit"]))


def _strict_dependencies(read, task, context, merge_policy, row):
    dependencies = {dep["task_id"]: dep for dep in context["dependencies"]}
    if set(task["dependencies"]) != set(dependencies) or any(d["status"] not in {"resolved", "closed"} for d in dependencies.values()):
        raise Hold("ordinary_prerequisite_unavailable")
    edges = read(f"/tasks/{task['id']}/delivery-dependencies")
    if merge_policy["unavailable"] and dependencies:
        row["next_owner"] = "pm"
        raise Hold(merge_policy["unavailable"])
    merges = _merge_decision(edges, merge_policy, row)
    # The server projects every ordinary link under the policy; a missing one has no decision.
    if not set(dependencies) <= {edge.get("target_id") for edge in edges if edge.get("kind") == "task"}:
        row["next_owner"] = "pm"
        raise Hold("merge_prerequisite_decision_unavailable")
    return dependencies, merges


def _confirm_prerequisites(read, merge_policy, row):
    """Recheck the server's prerequisite decision against the evidence this row recorded."""
    if merge_policy is None:
        return
    merges = _merge_decision(read(f"/tasks/{row['task_id']}/delivery-dependencies"), merge_policy, row)
    source = row.get("source", {})
    if source.get("prerequisite_merges", merges) != merges:
        row["next_owner"] = "pm"
        raise Hold("prerequisite_evidence_changed")
    # Re-prove containment on the live target, so a rewritten base is caught.
    provider, repository = merge_policy["provider"], merge_policy["repository"]
    target = _sha(provider.current_base(repository, merge_policy["branch"]))
    if (any(not provider.target_contains(repository, merge["merge_commit"], target) for merge in merges)
            or "prerequisite_merges" in source and not provider.target_contains(repository, source["head"], target)):
        row["next_owner"] = "pm"
        raise Hold("prerequisite_merge_not_in_target")


def _candidate(worker, read, source, scope, policy, roster, lane, row, previous):
    caps = worker.capabilities(required_features=WORKER_ROLE_FEATURES, required_scopes=WORKER_ROLE_SCOPES)
    actor = caps["actor"]
    if actor["id"] != row["actor_id"] or not _positive(actor.get("profile_id")):
        raise Hold("worker_capabilities_incompatible")
    decision = worker.get("/agent/me/work")
    if decision["actor"]["id"] != actor["id"] or decision["actor"]["profile_id"] != actor["profile_id"]:
        raise Hold("queue_actor_changed")
    row.update(queue_state=decision["state"], queue_revision=decision["queue_revision"], profile_id=actor["profile_id"])
    item = decision.get("current") or decision.get("next")
    if item is None:
        raise Hold((decision.get("recovery_codes") or [decision["state"]])[0])
    task, assignment = item["task"], item["assignment"]
    row.update(task_id=task["id"], task_version=task["version"], assignment_id=assignment["id"],
               assignment_version=assignment["task_version"], reviewer_profile_id=assignment["reviewer_profile_id"],
               queue_class=assignment["queue_class"], queue_rank=assignment["queue_rank"],
               forecast_start=task["start_date"], min_start_date=task["min_start_date"],
               not_before=assignment["not_before"], blockers=item["blocker_codes"])
    if (task["project_id"], task["iteration_id"]) != (scope["project_id"], scope["iteration_id"]):
        raise Hold("outside_iteration")
    if assignment["actor_id"] != actor["id"] or assignment["task_id"] != task["id"] or assignment["purpose"] != "execution":
        raise Hold("assignment_identity_changed")
    context_path = f"/agent/tasks/{task['id']}/context?assignment_id={assignment['id']}"
    if assignment["state"] == "queued" and "assignment_task_version_stale" in row["blockers"]:
        row["next_owner"] = "pm"
        row["reissue"] = {
            "cancel_assignment_id": assignment["id"], "expected_queue_revision": decision["queue_revision"],
            "replacement": {k: assignment[k] for k in ("task_id", "actor_id", "team_member_id", "purpose",
                                                        "queue_class", "queue_rank", "not_before", "reviewer_profile_id")},
            "expected_task_version": task["version"],
            "requires_routing_preview": (assignment.get("model_binding_id") is not None
                                         or caps.get("model_aware_routing", {}).get("effective_mode") == "enforced"),
        }
        raise Hold("reissue_same_worker_and_reviewer")
    if "delivery_prerequisite_unavailable" in row["blockers"]:
        row["delivery_holds"] = worker.get(context_path)["task"]["delivery_holds"]
        if row["delivery_holds"]:
            row["next_owner"] = (row["delivery_holds"][0].get("hold") or {}).get("next_owner") or "pm"
    approval = policy.get("stacks", {}).get(str(task["id"]))
    merge_policy = scope.get("merge_policy")
    if decision["state"] == "resume" and previous and previous.get("assignment_id") == assignment["id"]:
        # Keep an interrupted checkout traceable even if its approved input moves.
        for field in ("source", "checkout", "predecessor_versions"):
            if field in previous:
                row[field] = previous[field]
        if row.get("source", {}).get("predecessor_id"):
            _confirm_stack(worker, source, read, row, approval)
        try:
            _confirm_prerequisites(read, merge_policy, row)
        except Hold:
            # The live run keeps its slot, branch and evidence. Its worker pauses and reconciles.
            row["next_owner"] = "worker"
            raise
    if merge_policy is not None and approval is not None:
        # A pre-merge stack is a preparation artifact. It never authorizes a start under the policy.
        row["stack_approval"] = "preparation_only"
        approval = None
    if supplier_hold := next((code for code in row["blockers"] if code in SUPPLIER_LIMIT_HOLDS), None):
        row["next_owner"] = "pm"
        raise Hold(supplier_hold)
    if decision["state"] != "start_assigned" or decision.get("current") or row["blockers"]:
        raise Hold((row["blockers"] or decision.get("recovery_codes") or [decision["state"]])[0])
    context = worker.get(context_path)
    if (context["assignment"] != assignment or context["task"]["id"] != task["id"]
            or context["task"]["version"] != task["version"] or assignment["state"] != "queued"):
        raise Hold("queue_or_context_changed")
    task = context["task"]
    if context["start_ready"] is not True or task["delivery_holds"]:
        raise Hold((context["blocker_codes"] or ["start_readiness_hold"])[0])
    if task.get("canceled_at") or task["status"] not in {"active", "planned"}:
        raise Hold("task_unavailable")
    if (not task["assignee"] or assignment["team_member_id"] != task["assignee"]["id"]
            or not _positive(row["reviewer_profile_id"]) or actor["profile_id"] == row["reviewer_profile_id"]):
        raise Hold("capacity_owner_or_reviewer_mismatch")
    now = datetime.fromisoformat(decision["server_time"])
    if now.utcoffset() is None:
        raise Hold("server_time_unavailable")
    today = working_today(scope["timezone"], now)
    if (task["min_start_date"] and date.fromisoformat(task["min_start_date"]) > today
            or assignment["not_before"] and datetime.fromisoformat(assignment["not_before"]) > now):
        raise Hold("hard_start_hold")
    if date.fromisoformat(task["start_date"]) > today and policy.get("allow_early_start") is not True:
        raise Hold("early_start_authorization_required")
    _check_model(read, row, lane, caps, roster.get(actor["id"]), task, assignment)
    row["selection_key"] = item["selection_key"]
    return decision, context, approval


def _confirm_stack(worker, source, read, row, approval):
    if "predecessor_id" not in row["source"]:
        if approval:
            raise Hold("stack_approval_changed")
        return
    if not approval:
        raise Hold("stack_approval_changed")
    context = worker.get(f"/agent/tasks/{row['task_id']}/context?assignment_id={row['assignment_id']}")
    deps = {dep["task_id"]: dep for dep in context["dependencies"]}
    if source(deps, approval) != row["source"]:
        raise Hold("stack_approval_changed")
    # A provider lookup can outlive the WorkChord version it started with.
    pred = row["source"]["predecessor_id"]
    if read(f"/tasks/{pred}")["version"] != row["source"]["predecessor_version"]:
        raise Hold("stack_predecessor_changed")


def _prerequisite_hold(row, checked, basis):
    """Show the prerequisite hold and its owner on the lane that consumption withdrew."""
    for field in ("delivery_holds", "next_owner"):
        if field in checked and checked[field] != basis.get(field):
            row[field] = checked[field]


def _withdraw(row, exc):
    row.update(status="held", reason=str(exc) if isinstance(exc, Hold) else "dispatch_input_unavailable")
    row.pop("handoff_id", None)
    row.pop("begin", None)


def _read(client, endpoint, path):
    response = client.get(endpoint + path)
    if not response.is_success:
        raise Hold(f"workchord_read_unavailable_{response.status_code}")
    return response.json()


def _owners(scopes):
    """Yield the physical owners under the shared lock, including pre-upgrade attempts."""
    claimed_assignments = set()
    for key, journal in scopes.items():
        origin = _canonical_origin(journal["scope"]["instance"])
        for handoff, attempt in journal.get("begin_attempts", {}).items():
            # A terminal assignment also supersedes earlier observational
            # resume rows left in other journals. A refused start never ran.
            if not attempt.get("refusal"):
                claimed_assignments.add((origin, attempt["actor_id"], attempt["assignment_id"]))
            if not attempt.get("released"):
                yield key, handoff, attempt

    for key, journal in scopes.items():
        origin = _canonical_origin(journal["scope"]["instance"])
        for lane in journal["lanes"]:
            if lane["status"] == "reserved":
                yield key, lane["handoff_id"], lane
            elif lane["status"] == "begun" or (lane.get("queue_state") == "resume"
                                                and lane.get("reason") != "outside_iteration"):
                # Multiple profiles can observe the same live assignment.
                # Its recorded begin owns the original physical slot.
                if (origin, lane["actor_id"], lane["assignment_id"]) not in claimed_assignments:
                    yield key, None, lane


def _terminal_evidence(attempt, read):
    if run_id := attempt.get("run_id"):
        run = read(f"/agent/runs/{run_id}")
        if ((run["id"], run["assignment_id"], run["actor_id"], run["task_id"]) ==
                (run_id, attempt["assignment_id"], attempt["actor_id"], attempt["task_id"])
                and run["status"] in {"succeeded", "failed", "canceled"} and run["ended_at"]):
            return "run_" + run["status"]
        return None

    # A terminal assignment also fences an undelivered request. A missing
    # entry or a still-queued assignment proves nothing.
    query = {"task_id": attempt["task_id"], "actor_id": attempt["actor_id"], "purpose": "execution"}
    cursors = set()
    while True:
        page = read("/agent/assignments/page?" + urlencode(query))
        for item in page["items"]:
            if ((item["id"], item["task_id"], item["actor_id"], item["purpose"]) ==
                    (attempt["assignment_id"], attempt["task_id"], attempt["actor_id"], "execution")):
                return "assignment_" + item["state"] if item["state"] in {"fulfilled", "cancelled"} else None
        cursor = page["next_cursor"]
        if not page["has_more"] or not cursor or cursor in cursors:
            return None
        cursors.add(cursor)
        query["cursor"] = cursor


def _begin_refused(status, detail):
    if not isinstance(detail.get("message"), str) or not detail["message"]:
        return False
    if status == 409 and detail["code"] == "agent_state_conflict":
        return (detail["message"] in {"Assignment is not queued execution work", "Actor has reached max_parallel_work",
                                      "Assignment is not the server-selected next work item"}
                or detail["message"].startswith(("Queue revision conflict:", "Work is not start-ready:")))
    return (status, detail["code"]) in {
        (400, "agent_validation_error"), (403, "agent_permission_denied"), (404, "agent_resource_not_found"),
        (409, "maintenance_window_admission_closed"), (409, "task_version_conflict"),
        (409, "model_binding_stale"), (409, "resolved_model_mismatch"), (409, "routing_selection_pending"),
        (409, "model_aware_assignment_required"), (409, "model_aware_begin_required"),
        (409, "model_aware_assignment_inactive"), (409, "execution_publisher_unverifiable"),
        (409, "retained_output_attestation_required"),
        *((409, code) for code in SUPPLIER_LIMIT_HOLDS),
    }


def _consume(handoff_id, old, rows, workers, policy, source, read, probe_slots, save, confirm_owner, merge_policy=None):
    attempts = old["begin_attempts"]
    issued = next((r for r in old["lanes"] if r.get("handoff_id") == handoff_id
                   and r["status"] == "reserved"), None)
    prior_attempt = attempts.get(handoff_id)
    basis = prior_attempt or issued
    if not basis or basis.get("released") or basis.get("refusal"):
        raise Hold("unknown_or_withdrawn_handoff")
    row = next((r for r in rows if r["actor_id"] == basis["actor_id"]), {})
    confirm_owner(row, basis, handoff_id)
    worker = workers[basis["actor_id"]]
    approval = None if merge_policy else policy.get("stacks", {}).get(str(basis["task_id"]))
    checked = dict(basis)
    try:
        _confirm_stack(worker, source, read, basis, approval)
        _confirm_prerequisites(read, merge_policy, checked)
        if reason := _slot_hold(basis, probe_slots()):
            raise Hold(reason)
    except LANE_ERRORS as exc:
        _withdraw(row, exc)
        _prerequisite_hold(row, checked, basis)
        save()
        raise Hold(row["reason"]) from exc
    # Persist the exact body before POST. After a lost response, only
    # the same issued fence can replay against WorkChord's live receipt.
    attempt = attempts.setdefault(handoff_id, dict(basis))
    _withdraw(row, Hold("begin_outcome_unknown"))
    save()
    try:
        response = worker.client.post(worker.origin + "/agent/me/work/begin", json=basis["begin"],
                                      headers={"Idempotency-Key": handoff_id})
    except httpx.TransportError as exc:
        raise Hold("begin_outcome_unknown") from exc
    if not response.is_success:
        reason = f"workchord_begin_refused_{response.status_code}"
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        if isinstance(detail, dict) and isinstance(detail.get("code"), str):
            reason = detail["code"]
            # A structured WorkChord rejection of the first delivery establishes
            # noncommit. A generic HTTP error or a stale live fence does not.
            if not prior_attempt and _begin_refused(response.status_code, detail):
                attempt["refusal"] = reason
                if probe_slots().get(basis["slot"], {}).get("state") == "free":
                    attempt["released"] = reason
        _withdraw(row, Hold(reason))
        if reason in SUPPLIER_LIMIT_HOLDS:
            row["next_owner"] = "pm"
        save()
        raise Hold(reason)
    try:
        receipt = AgentWorkBeginResponse.model_validate(response.json())
        run = receipt.run
        if (receipt.assignment.id != basis["assignment_id"] or receipt.task.id != basis["task_id"]
                or receipt.assignment.actor_id != basis["actor_id"] or receipt.assignment.state != "accepted"
                or run.actor_id != basis["actor_id"] or run.task_id != basis["task_id"] or run.status != "running"
                or run.id != attempt.get("run_id", run.id) or run.assignment_id != basis["assignment_id"]
                or run.claim_generation != receipt.claim_generation
                or not receipt.claim_id or ("model_binding_id" in basis and
                    (run.model_binding_id, run.model_binding_revision, run.resolved_model_id)
                    != (basis["model_binding_id"], basis["model_binding_revision"], basis["model_alias"]))):
            raise ValueError("begin receipt identity mismatch")
    except ValueError as exc:
        _withdraw(row, Hold("begin_receipt_mismatch"))
        save()
        raise Hold("begin_receipt_mismatch") from exc
    attempt["run_id"] = run.id
    # WorkChord and the provider have separate transaction boundaries.
    # Withhold the launch receipt if the approved input moved during begin.
    checked = dict(basis)
    try:
        _confirm_stack(worker, source, read, basis, approval)
        _confirm_prerequisites(read, merge_policy, checked)
        if reason := _slot_hold(basis, probe_slots()):
            raise Hold(reason)
    except LANE_ERRORS as exc:
        _withdraw(row, exc)
        _prerequisite_hold(row, checked, basis)
        row.update(run_id=run.id, next_owner="worker")
        save()
        raise Hold(f"WorkChord began the run. Reconcile before launch: {row['reason']}") from exc
    row.update(status="begun", reason="begin_confirmed", run_id=run.id)
    row.pop("begin", None)
    row.pop("handoff_id", None)
    save()
    return receipt.model_dump(mode="json")


def _canonical_origin(origin):
    return str(httpx.URL(origin)).rstrip("/")


def dispatch(args):
    root = args.repository_root.resolve()
    if any(p.resolve().is_relative_to(root) for p in (args.instance_profile, args.host_profile)):
        raise Hold("Use operator-owned instance and host profiles outside the candidate")
    profiles = load_profiles(root, args.instance_profile, args.host_profile)
    instance, host, repo = (profiles[k] for k in ("instance", "host", "repository"))
    policy = instance["dispatch"]
    origin = instance["base_url"]
    stage_lists = [instance["requested_stages"], *(p["authorized_stages"] for p in (repo, host, instance))]
    if not _service_origin(origin) or any(not isinstance(stages, list) or "execute" not in stages for stages in stage_lists):
        raise Hold("dispatch_outside_authorized_profile")
    origin = _canonical_origin(origin)
    scope = {"instance": origin, "project_id": policy["project_id"], "iteration_id": policy["iteration_id"],
             "repository": policy["repository"], "base": repo["base_branch"]}
    if (not _positive(scope["project_id"]) or not _positive(scope["iteration_id"])
            or not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", scope["repository"])
            or scope["repository"].split("/")[1] in {".", ".."}):
        raise Hold("dispatch_scope_invalid")
    publication._check_remote(root, repo["remote"], scope["repository"])
    if publication._git(root, "remote", "get-url", repo["remote"]) != repo["remote_url"]:
        raise Hold("dispatch_repository_changed")
    state_root = (root / host["state_root"]).resolve()
    if root.is_relative_to(state_root) or state_root.is_relative_to(root):
        raise Hold("Use a shared dispatch state directory outside the candidate")
    journal = state_root / "dispatch.json"
    scope_key = digest(scope)
    provider = publication.GitHubCli(repository_root=root)
    with publication._journal_lock(journal), ExitStack() as resources:
        ledger = load_json(journal) if journal.exists() else {"scopes": {}}
        # Older ledgers used the literal profile URL. Fold equivalent journals
        # into this reconciliation and retain all prior mappings as history.
        old = ledger["scopes"].get(scope_key, {"lanes": [], "history": []})
        for key, prior in list(ledger["scopes"].items()):
            canonical = {**prior["scope"], "instance": _canonical_origin(prior["scope"]["instance"])}
            if key != scope_key and canonical == scope:
                del ledger["scopes"][key]
                if not old["lanes"] and not old.get("begin_attempts") and not old["history"]:
                    old = prior
                else:
                    old["history"].extend([*prior["history"], prior["lanes"]])
                    for handoff, attempt in prior.get("begin_attempts", {}).items():
                        saved = old.setdefault("begin_attempts", {}).setdefault(handoff, attempt)
                        if saved != attempt:
                            raise Hold("conflicting_begin_history")
        attempts = old.setdefault("begin_attempts", {})
        previous = {row["actor_id"]: row for row in old["lanes"]}
        for attempt in attempts.values():
            if not attempt.get("released"):
                prior = previous.get(attempt["actor_id"], {})
                if (_positive(prior.get("run_id")) and prior.get("assignment_id") == attempt["assignment_id"]
                        and prior.get("task_id") == attempt["task_id"] and prior["slot"] == attempt["slot"]):
                    # Older journals stored a confirmed run ID only on its lane.
                    attempt.setdefault("run_id", prior["run_id"])
                previous[attempt["actor_id"]] = attempt
        admin = resources.enter_context(httpx.Client(headers={"X-Admin-API-Key": _secret(instance, policy["reader_secret_ref"])},
                                                    timeout=20))
        endpoint = publication._endpoint(origin)
        read = partial(_read, admin, endpoint)

        source = partial(_source, read, provider, scope, review_root=args.instance_profile.resolve().parent, repository_root=root)
        features = read("/tasks/capabilities")
        if features["ready"] is not True or not {"profile-availability-v1", "delivery-dependencies-v1"} <= set(features["features"]):
            raise Hold("capacity_or_dependency_capability_unavailable")
        roster = {r["id"]: r for r in read("/agent/actors")}
        project = read(f"/projects/{scope['project_id']}")
        if project["id"] != scope["project_id"]:
            raise Hold("project_identity_changed")
        merge_policy = _merge_policy(read, policy, scope, provider)
        rows, candidates, workers = [], [], {}
        for lane in policy["workers"]:
            actor_id = lane["actor_id"]
            if not _positive(actor_id) or any(r["actor_id"] == actor_id for r in rows):
                raise Hold("duplicate_or_invalid_actor")
            row = {"actor_id": actor_id, "slot": lane["slot"], "status": "held"}
            rows.append(row)
            try:
                worker = publication.WorkChordClient(origin, _secret(instance, lane["secret_ref"]))
                workers[actor_id] = worker
                resources.callback(worker.client.close)
                if worker.origin != endpoint:
                    raise Hold("dispatch_endpoint_mismatch")
                decision, context, approval = _candidate(worker, read, source, {**scope, "timezone": project["timezone"],
                                                                                "merge_policy": merge_policy},
                                      policy, roster, lane, row, previous.get(actor_id))
                candidates.append((row, worker, decision, context, approval))
            except LANE_ERRORS as exc:
                row["reason"] = str(exc) if isinstance(exc, Hold) else "dispatch_input_unavailable"

        probe_slots = partial(_runtime_slots, host, args.host_profile.resolve().parent, instance["secret_refs"].values())
        finished = []
        for attempt in attempts.values():
            if attempt.get("released"):
                continue
            try:
                reason = attempt.get("refusal") or _terminal_evidence(attempt, read)
            except LANE_ERRORS:
                continue
            if reason:
                finished.append((attempt, reason))
        slots = probe_slots()
        for row in rows:
            row["runtime_state"] = slots.get(row["slot"], {}).get("state", "unavailable")
        for attempt, reason in finished:
            if slots.get(attempt["slot"], {}).get("state") == "free":
                attempt["released"] = reason
        ledger["scopes"][scope_key] = {**old, "scope": scope, "lanes": rows}
        owners = list(_owners(ledger["scopes"]))
        occupied = {owner["slot"] for _, _, owner in owners}
        tasks = set()
        profiles_used = {r["profile_id"] for r in roster.values() if r["accepted_assignments"] or r["running_runs"]}
        for key, _, owner in owners:
            if _canonical_origin(ledger["scopes"][key]["scope"]["instance"]) == origin:
                profiles_used.add(owner["profile_id"])
                tasks.add(owner["task_id"])

        def prepare(row, worker, decision, context, approval):
            latest = worker.get("/agent/me/work")
            if (latest["state"] != "start_assigned" or latest["queue_revision"] != decision["queue_revision"]
                    or latest["next"] != decision["next"] or latest.get("current")):
                raise Hold("queue_changed_during_dispatch")
            task = context["task"]
            now = datetime.fromisoformat(latest["server_time"])
            _supplier_start(read, row)
            try:
                row["capacity"] = _capacity(read, task, row["profile_id"], now, working_today(project["timezone"], now))
            except Hold as exc:
                if details := getattr(exc, "details", None):
                    row["capacity_hold"] = details
                raise
            updated = worker.get(f"/agent/tasks/{task['id']}/context?assignment_id={row['assignment_id']}")
            if (updated["start_ready"] is not True or updated["task"]["version"] != task["version"]
                    or updated["assignment"] != context["assignment"] or updated["dependencies"] != context["dependencies"]):
                raise Hold("context_changed_during_dispatch")
            if merge_policy is None:
                dependencies, merges = _dependencies(read, task, updated), None
            else:
                dependencies, merges = _strict_dependencies(read, task, updated, merge_policy, row)
            row["predecessor_versions"] = {str(k): d["version"] for k, d in dependencies.items()}
            try:
                row["source"] = source(dependencies, approval, merges=merges)
            except Hold:
                if merges is not None:
                    row["next_owner"] = "pm"
                raise
            prior = previous.get(row["actor_id"], {})
            keep_checkout = prior.get("checkout") and prior.get("source") == row["source"]
            if (args.prepare_stacks or keep_checkout) and "predecessor_id" in row["source"]:
                row["checkout"] = _source_checkout(root, repo["remote"], state_root, row, provider, scope["repository"])
            row["begin"] = {"assignment_id": row["assignment_id"], "queue_revision": row["queue_revision"]}
            if "model_binding_id" in row:
                row["begin"].update(model_binding_id=row["model_binding_id"], model_binding_revision=row["model_binding_revision"],
                                    resolved_model_id=row["model_alias"])
            else:
                row["begin"]["model"] = row["model_alias"]
            row["handoff_id"] = digest({"scope": scope, **{key: row[key] for key in HANDOFF_FIELDS}})
            while attempts.get(row["handoff_id"], {}).get("released"):
                row["handoff_id"] = digest({"replaces": row["handoff_id"]})
            row.update(status="reserved", reason="start_assigned")

        candidates.sort(key=lambda c: (c[0]["selection_key"], c[0]["actor_id"]))
        pending = candidates
        while pending:
            waiting = []
            for candidate in pending:
                row = candidate[0]
                if reason := _slot_hold(row, slots):
                    row["reason"] = reason
                    continue
                if row["slot"] in occupied or row["profile_id"] in profiles_used or row["task_id"] in tasks:
                    row["reason"] = "capacity_reserved"
                    waiting.append(candidate)
                    continue
                try:
                    prepare(*candidate)
                except LANE_ERRORS as exc:
                    _withdraw(row, exc)
                    continue
                occupied.add(row["slot"])
                profiles_used.add(row["profile_id"])
                tasks.add(row["task_id"])

            # Preparing another checkout can invalidate an earlier reservation.
            # Confirm every surviving handoff before the final physical probe.
            provisional = [c for c in candidates if c[0]["status"] == "reserved"]
            if not provisional:
                break
            withdrawn = []
            for row, worker, _, _, approval in provisional:
                try:
                    if approval:
                        _confirm_stack(worker, source, read, row, approval)
                    _confirm_prerequisites(read, merge_policy, row)
                    if worker.get("/agent/me/maintenance-windows/current")["window"] is not None:
                        raise Hold("maintenance_window_admission_closed")
                except LANE_ERRORS as exc:
                    _withdraw(row, exc)
                    withdrawn.append(row)

            slots = probe_slots()
            for row in rows:
                row["runtime_state"] = slots.get(row["slot"], {}).get("state", "unavailable")
                if row["status"] == "reserved" and (reason := _slot_hold(row, slots)):
                    _withdraw(row, Hold(reason))
                    withdrawn.append(row)

            if not withdrawn:
                break
            for row in withdrawn:
                occupied.remove(row["slot"])
                profiles_used.remove(row["profile_id"])
                tasks.remove(row["task_id"])
            # Only capacity waiters retry, in their original order. Each new
            # round permanently excludes at least one withdrawn contender.
            pending = waiting

        for attempt in attempts.values():
            if attempt.get("released"):
                continue
            for row in rows:
                if row.get("assignment_id") != attempt["assignment_id"] or row["actor_id"] != attempt["actor_id"]:
                    continue
                if row["reason"] == "capacity_reserved" and row["slot"] == attempt["slot"]:
                    row["reason"] = "begin_outcome_unknown"
                if "run_id" in attempt:
                    row.update(run_id=attempt["run_id"], next_owner="worker")

        history = old["history"]
        if old["lanes"] and old["lanes"] != rows:
            history.append(old["lanes"])
        result = {"scope": scope, "lanes": rows}

        def save():
            result["reservation_count"] = sum(r["status"] == "reserved" for r in rows)
            ledger["scopes"][scope_key] = {**result, "history": history, "begin_attempts": attempts}
            try:
                write_json_atomic(journal, ledger)
            except OSError as exc:
                raise Hold("Cannot save dispatch journal") from exc

        def confirm_owner(row, basis, handoff):
            for key, fence, owner in _owners(ledger["scopes"]):
                if (key, fence) == (scope_key, handoff):
                    continue
                same_origin = _canonical_origin(ledger["scopes"][key]["scope"]["instance"]) == origin
                if (owner["slot"] == basis["slot"] or same_origin and
                        (owner["profile_id"] == basis["profile_id"] or owner["task_id"] == basis["task_id"])):
                    raise Hold("capacity_reserved")
            if row.get("handoff_id") == handoff:
                return
            if (handoff in attempts and row.get("assignment_id") == basis["assignment_id"]
                    and row["slot"] == basis["slot"]):
                if row["reason"] == "resume" and row.get("source") == basis["source"]:
                    return
                if row["reason"] == "begin_outcome_unknown":
                    # Revalidate a queued retry without publishing a fresh reservation.
                    candidate = next(c for c in candidates if c[0] is row)
                    checked = dict(row)
                    prepare(checked, *candidate[1:])
                    if candidate[1].get("/agent/me/maintenance-windows/current")["window"] is not None:
                        raise Hold("maintenance_window_admission_closed")
                    if all(checked[field] == basis[field] for field in HANDOFF_FIELDS):
                        return
                    raise Hold("handoff_changed")
            raise Hold(row.get("reason", "handoff_changed") if row.get("status") == "held" else "handoff_changed")

        save()
        if args.consume:
            result["begin_receipt"] = _consume(args.consume, old, rows, workers, policy, source, read,
                                               probe_slots, save, confirm_owner, merge_policy)
        print(json.dumps(result))
        return 0
