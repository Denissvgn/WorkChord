"""Compare two PM-only reads of one proposed handoff. No dispatch or approval tokens."""

from __future__ import annotations

import hashlib
import json
from urllib.parse import urlencode

FEATURE = "reviewer-feasibility-v1"
IDENTITIES = ("expected_task_version", "executor_actor_id", "executor_binding_id",
              "reviewer_profile_id", "reviewer_binding_id")
REVISIONS = {"task", "policy", "assessment", "iteration", "team", "topology", "rollout", "contributors",
             "publisher_policy", "executor_binding", "executor_profile", "executor_catalog",
             "reviewer_binding", "reviewer_profile", "reviewer_catalog", "executor_queue", "reviewer_queue"}


def _hold(reason):
    return {"status": "insufficient", "blocker_codes": [reason], "responsible_role": "pm",
            "next_step": "Refresh the proposed handoff and select again before issuing work."}


def check_reviewer(read, task_id, *, expected_task_version, executor_actor_id, executor_binding_id,
                   reviewer_profile_id, reviewer_binding_id, assessment_id=None, confirm=None):
    """Call before selection, then again with the original fingerprint immediately before the write."""
    fields = dict(expected_task_version=expected_task_version, executor_actor_id=executor_actor_id,
                  executor_binding_id=executor_binding_id, reviewer_profile_id=reviewer_profile_id,
                  reviewer_binding_id=reviewer_binding_id)
    if assessment_id is not None:
        fields["assessment_id"] = assessment_id
    if not all(type(value) is int and value > 0 for value in (task_id, *fields.values())):
        return _hold("invalid_proposal")
    reply = read(f"/agent/tasks/{task_id}/reviewer-feasibility?" + urlencode(fields))
    if not isinstance(reply, dict):
        return _hold("reviewer_inputs_unavailable")
    if reply.get("status") in ("blocked", "insufficient"):
        return {key: reply.get(key) for key in ("status", "blocker_codes", "responsible_role", "next_step",
                                                "next_step_code", "required_skill_levels", "observed_skill_levels")}
    expected = {"task_id": task_id, "task_version": fields.pop("expected_task_version"), **fields}
    required = reply.get("required_skill_levels")
    observed = reply.get("observed_skill_levels")
    revisions = reply.get("revisions")
    if (reply.get("status") != "eligible" or reply.get("blocker_codes") != []
            or any(type(reply.get(k)) is not int or reply[k] != v for k, v in expected.items())
            or type(reply.get("assessment_id")) is not int or reply["assessment_id"] <= 0
            or type(reply.get("reviewer_actor_id")) is not int or reply["reviewer_actor_id"] <= 0
            or reply["reviewer_actor_id"] == executor_actor_id
            or type(reply.get("different_publisher_required")) is not bool
            or not isinstance(required, dict) or not isinstance(observed, dict)
            or any(type(level) is not int or type(observed.get(key)) is not int or observed[key] < level
                   for key, level in required.items())
            or not isinstance(revisions, dict) or revisions.get("rollout") not in ("shadow", "enforced")
            or not all(isinstance(revisions.get(k), str) and revisions[k] for k in REVISIONS)
            or revisions["task"] != str(expected_task_version)
            or revisions["assessment"] != str(reply["assessment_id"])):
        return _hold("reviewer_inputs_unavailable")
    basis = {k: v for k, v in reply.items() if k != "next_step"}
    signature = hashlib.sha256(json.dumps(basis, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if confirm is not None and signature != confirm:
        return _hold("reviewer_inputs_changed")
    return {**reply, "fingerprint": signature}
