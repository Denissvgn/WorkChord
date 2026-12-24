"""Verified review and delivery facts of submitted work, as task reads show them.

Every state starts from ``unknown`` or from a recorded WorkChord fact. A state
never follows from another one: a passed review says nothing about the merge, a
merge nothing about a deployment, and a closed status nothing about acceptance.
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class DeliverySubmission(BaseModel):
    """The submitted run that delivers the task's current evidence."""

    actor_id: int = Field(description="The agent actor that submitted the run.")
    assignment_id: Optional[int] = Field(default=None, description="The execution assignment of the run.")
    run_id: int = Field(description="The submitted attempt.")
    commit_sha: Optional[str] = Field(default=None, description="The submitted commit; null when none is named.")
    pull_request: Optional[str] = Field(default=None, description="The submitted pull request URL, if any.")
    submitted_at: Optional[datetime] = Field(default=None, description="When the run ended.")


class DeliveryReview(BaseModel):
    state: Literal["unassigned", "assigned", "stale", "approved", "accepted", "unknown"] = Field(description=(
        "unassigned: submitted work with no live verification assignment (a person may still review it). "
        "assigned: a live assignment covers the task as it is now. stale: the live assignment no longer covers "
        "the task, or its actor may not verify; the review must be assigned again before a verdict counts. "
        "approved: a current approval waits for the delivery merge. accepted: closed with recorded acceptance. "
        "unknown: closed without recorded acceptance."))
    assignment_id: Optional[int] = None
    actor_id: Optional[int] = Field(default=None, description="The verifier actor of the assignment or approval.")
    reviewer_name: Optional[str] = Field(default=None, description="The verifier agent's name; null for a person's approval.")
    approval_id: Optional[int] = None
    approver_kind: Optional[Literal["agent", "person", "operator"]] = None


class DeliveryChecks(BaseModel):
    """Check runs GitHub reported for exactly the submitted commit."""

    state: Literal["unknown", "none", "pending", "success", "failure"] = "unknown"
    total: Optional[int] = None


class DeliveryMerge(BaseModel):
    state: Literal["unknown", "draft", "open", "closed_unmerged", "head_changed", "wrong_target", "merged"] = Field(
        default="unknown", description=(
            "What GitHub showed for the submitted pull request and commit. head_changed: the pull request now has "
            "another head, so nothing is known about the submitted commit's merge. wrong_target: merged outside the "
            "project's target branch. merged: verified on the intended target."))
    target_branch: Optional[str] = Field(default=None, description="The observed base branch of the pull request.")
    head_sha: Optional[str] = Field(default=None, description="The observed head of the pull request.")
    merge_commit_sha: Optional[str] = None
    merged_at: Optional[datetime] = None


class DeliveryDeployment(BaseModel):
    """The newest recorded deployment of exactly this delivery, from a release that holds the task."""

    state: Literal["unknown", "deployed"] = "unknown"
    acceptance_decision: Optional[Literal["accepted", "blocked", "not_run"]] = None
    environment: Optional[str] = None
    source_revision: Optional[str] = None
    release_id: Optional[int] = None
    deployed_at: Optional[datetime] = None


class DeliveryEvidence(BaseModel):
    artifact_revision: int = Field(description="The task evidence revision these facts describe.")
    submission: Optional[DeliverySubmission] = Field(default=None, description=(
        "Null when no submitted run delivers the current evidence, such as work a person resolved."))
    review: DeliveryReview
    checks: DeliveryChecks = Field(default_factory=DeliveryChecks)
    merge: DeliveryMerge = Field(default_factory=DeliveryMerge)
    deployment: DeliveryDeployment = Field(default_factory=DeliveryDeployment)
    next_owner: Literal["worker", "pm", "reviewer", "none"]
    last_activity_at: Optional[datetime] = Field(default=None, description=(
        "The newest recorded time among the submission, review assignment, approval, merge, deployment "
        "and acceptance shown here."))
