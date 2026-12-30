"""Verified review and delivery facts of submitted work, as task reads show them.

Every state starts from ``unknown`` or from a recorded WorkChord fact. A state
never follows from another one: a passed review says nothing about the merge, a
merge nothing about a deployment, and a closed status nothing about acceptance.
A detail WorkChord has no record of is left out of the response.
"""

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


def _detail(description: Optional[str] = None) -> Any:
    """An optional detail that the response omits while nothing is recorded."""
    return Field(default=None, exclude_if=lambda value: value is None, description=description)


class DeliverySubmission(BaseModel):
    """The submitted run that delivers the task's current evidence."""

    actor_id: int = Field(description="The agent actor that submitted the run.")
    assignment_id: Optional[int] = _detail("The execution assignment of the run.")
    run_id: int = Field(description="The submitted attempt.")
    commit_sha: Optional[str] = _detail("The submitted commit, when the run names one.")
    pull_request: Optional[str] = _detail("The submitted pull request URL, if any.")
    submitted_at: Optional[datetime] = _detail("When the run ended.")


class DeliveryReview(BaseModel):
    state: Literal["unassigned", "assigned", "stale", "approved", "accepted", "unknown"] = Field(description=(
        "unassigned: submitted work with no live verification assignment (a person may still review it). "
        "assigned: a live assignment covers the task as it is now. stale: the live assignment no longer covers "
        "the task, or its actor may not verify; the review must be assigned again before a verdict counts. "
        "approved: a current approval waits for the delivery merge. accepted: closed with recorded acceptance. "
        "unknown: closed without recorded acceptance."))
    assignment_id: Optional[int] = _detail()
    actor_id: Optional[int] = _detail("The verifier actor of the assignment or approval.")
    reviewer_name: Optional[str] = _detail("The verifier agent's name; absent for a person's approval.")
    approval_id: Optional[int] = _detail()
    approver_kind: Optional[Literal["agent", "person", "operator"]] = _detail()


_COUNTS = (
    "How many of the listed runs ended which way, such as success, failure, cancelled, running or replaced; "
    "a replaced run is a cancelled or stale one that a newer run of the same check took over.")
_UNFINISHED = "True when checks still ran at that read and it is too old to say that they run now."


class DeliveryChecks(BaseModel):
    """Check runs GitHub reported for exactly the submitted commit."""

    state: Literal["unknown", "none", "pending", "success", "failure"] = Field(default="unknown", description=(
        "failure: at least one check failed, timed out, was cancelled or waits for an approval, also while others "
        "still run. pending: none failed and some still run. success: every listed run passed or was skipped, and "
        "one passed. none: no check ran."))
    total: Optional[int] = _detail()
    observed_at: Optional[datetime] = _detail("When the refresh that stored these checks read them.")
    counts: Optional[dict[str, int]] = _detail(_COUNTS)
    unfinished_long_ago: Optional[bool] = _detail(_UNFINISHED)


class DeliveryPostMergeChecks(BaseModel):
    """The checks GitHub ran on the merge commit on the target branch, as catch-up last listed their runs."""

    state: Literal["not_read", "unknown", "none", "pending", "success", "failure"] = Field(description=(
        "not_read: nothing was read for this merge commit. unknown: it was read without a result, or the latest "
        "read of the pull request failed. The other values are those of checks."))
    observed_at: Optional[datetime] = _detail("When these runs were listed.")
    counts: Optional[dict[str, int]] = _detail(_COUNTS)
    unfinished_long_ago: Optional[bool] = _detail(_UNFINISHED)


class DeliveryMerge(BaseModel):
    state: Literal["unknown", "draft", "open", "closed_unmerged", "head_changed", "wrong_target", "merged"] = Field(
        default="unknown", description=(
            "What GitHub showed for the submitted pull request and commit. head_changed: the pull request now has "
            "another head, so nothing is known about the submitted commit's merge. wrong_target: merged outside the "
            "project's target branch. merged: verified on the intended target."))
    target_branch: Optional[str] = _detail("The observed base branch of the pull request.")
    head_sha: Optional[str] = _detail("The observed head of the pull request.")
    merge_commit_sha: Optional[str] = _detail(
        "The merge GitHub reported for the head in head_sha; with head_changed it does not deliver the submitted commit.")
    merged_at: Optional[datetime] = _detail()
    observed_at: Optional[datetime] = _detail(
        "When GitHub last reported on the pull request; an unmerged state may have changed since.")


class DeliveryEnvironment(BaseModel):
    """What the recorded deployments of one environment say about this delivery."""

    environment: str
    status: Literal["failed", "rolled_back", "replaced", "not_verified", "unknown", "deployed"] = Field(description=(
        "deployed: an accepted deployment holds the work. failed and not_verified: the deployment with the work was "
        "blocked, or had no acceptance run. rolled_back: an earlier revision is deployed again; replaced: another "
        "revision without the merge. unknown: see reason."))
    reason: Optional[Literal["earlier_revision", "attempt_not_compared", "attempt_after_not_compared", "not_compared"]] = (
        _detail("Why the status is unknown; GitHub catch-up compares the deployed revision."))
    later_not_compared: Optional[bool] = _detail(
        "deployed, although a later accepted deployment of a new revision is not compared yet.")
    acceptance_decision: Literal["accepted", "blocked", "not_run"] = Field(
        description="Of the deployment that decided the status.")
    source_revision: str
    release_id: Optional[int] = _detail()
    deployed_at: datetime


class DeliveryDeployment(BaseModel):
    """Where this delivery is deployed, from the recorded deployments of the project.

    An environment is listed once a release that holds the task deployed there and some deployment there held the
    delivery. ``state`` is deployed only when the worst of them is, and the fields beside it describe that one.
    """

    state: Literal["unknown", "deployed"] = "unknown"
    acceptance_decision: Optional[Literal["accepted", "blocked", "not_run"]] = _detail()
    environment: Optional[str] = _detail()
    source_revision: Optional[str] = _detail()
    release_id: Optional[int] = _detail()
    deployed_at: Optional[datetime] = _detail()
    environments: list[DeliveryEnvironment] = Field(
        default_factory=list, exclude_if=lambda value: not value, description="Worst first.")
    own_not_compared: Optional[bool] = _detail(
        "A release that holds the task deployed a revision that is not compared yet, where nothing is listed.")


class DeliveryEvidence(BaseModel):
    artifact_revision: int = Field(description="The task evidence revision these facts describe.")
    submission: Optional[DeliverySubmission] = Field(default=None, description=(
        "Null when no submitted run delivers the current evidence, such as work a person resolved."))
    review: DeliveryReview
    checks: DeliveryChecks = Field(default_factory=DeliveryChecks)
    merge: DeliveryMerge = Field(default_factory=DeliveryMerge)
    deployment: DeliveryDeployment = Field(default_factory=DeliveryDeployment)
    post_merge_checks: Optional[DeliveryPostMergeChecks] = _detail("Present once the merge is verified.")
    other_pull_requests: Optional[int] = _detail("Linked pull requests besides the submitted one; they are not shown.")
    next_owner: Literal["worker", "pm", "reviewer", "none"]
    last_activity_at: Optional[datetime] = _detail(
        "The newest recorded time among the submission, review assignment, approval, merge, deployment "
        "and acceptance shown here.")
