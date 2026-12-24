"""The receipt of an approval that waits for its delivery merge, for agents and people alike."""

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

from app.schemas.task_domain import RefusalNextStep


class AgentMergeApprovalReceipt(BaseModel):
    """A non-closing independent approval of one exact submitted candidate, waiting for its merge."""

    id: int
    task_id: int
    approver_kind: Literal["agent", "person", "operator"] = Field(default="agent", description=(
        "agent: an assigned verifier, which closes the task from this receipt after the merge. person: the "
        "independent reviewer. operator: an accountable review override with its recorded reason. A person's or "
        "operator's approval closes the task when WorkChord verifies the merge; work that depends on it starts "
        "only after that."))
    assignment_id: Optional[int] = Field(default=None, description="The review assignment of an agent's approval.")
    actor_id: Optional[int] = Field(default=None, description="The verifier actor of an agent's approval.")
    principal_id: Optional[int] = Field(default=None, description="The principal the approval is attributed to.")
    override_reason: Optional[str] = Field(default=None, description="An operator's recorded reason for the override.")
    state: Literal["pending", "closed", "stale"] = Field(description=(
        "pending waits for a verified merge, closed closed the task, stale can never close it because the "
        "task's context or submission changed after the approval, or because the delivery is not identified."))
    stale_reasons: list[str] = Field(default_factory=list, description=(
        "Why the approval is stale: task_not_implemented, evidence_changed, task_context_changed, "
        "submission_changed, or delivery_unidentified when the approval or the submission names no single pull "
        "request and full commit."))
    next_step: Optional[RefusalNextStep] = Field(default=None, description=(
        "How to resubmit and review the work again when the delivery is not identified; null otherwise."))
    close_ready: bool = Field(description="The task can close from this receipt now.")
    merge_hold: Optional[dict[str, Any]] = Field(default=None, description=(
        "Why the delivery pull request does not count as merged yet; null once WorkChord verified the merge."))
    reviewed_task_version: int
    brief_revision: int
    artifact_revision: int
    run_id: Optional[int] = None
    candidate_digest: Optional[str] = None
    commit_sha: Optional[str] = None
    pr_url: Optional[str] = None
    hold_reason: str = Field(description="The merge hold recorded when the approval was made.")
    closed_task_version: Optional[int] = None
    created_at: datetime
    closed_at: Optional[datetime] = None
