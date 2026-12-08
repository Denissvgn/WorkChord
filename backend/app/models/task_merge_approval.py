"""An independent approval recorded while the work's delivery pull request is not yet merged.

The reviewer's pass for the exact submitted candidate is kept here without
closing the task. Once WorkChord observes a provider-confirmed merge of that
same candidate into the intended target, an agent reviewer closes the task from
this receipt, and a person's or operator's approval closes it when the merge is
verified. A receipt whose task context changed after the approval is stale and
can never close the task.

``approver_kind`` says who approved: ``agent`` (an assigned verifier, with its
assignment and actor), ``person`` (the independent reviewer, attributed by
principal) or ``operator`` (an accountable review override, attributed by
principal and with its recorded reason).
"""

from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time import UTCDateTime, utc_now


class TaskMergeApproval(Base):
    __tablename__ = "task_merge_approvals"
    __table_args__ = (
        CheckConstraint("approver_kind IN ('agent', 'person', 'operator')", name="ck_task_merge_approvals_approver_kind"),
        # An agent's approval names its review assignment and actor; a person's or operator's names its principal.
        CheckConstraint("approver_kind <> 'agent' OR (assignment_id IS NOT NULL AND actor_id IS NOT NULL)",
                        name="ck_task_merge_approvals_agent_identity"),
        CheckConstraint("approver_kind = 'agent' OR principal_id IS NOT NULL", name="ck_task_merge_approvals_principal"),
        CheckConstraint("approver_kind <> 'operator' OR override_reason IS NOT NULL",
                        name="ck_task_merge_approvals_override_reason"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    assignment_id: Mapped[int | None] = mapped_column(ForeignKey("agent_task_assignments.id", ondelete="CASCADE"),
                                                      index=True, nullable=True)
    actor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    approver_kind: Mapped[str] = mapped_column(String(16), nullable=False, default="agent", server_default="agent")
    principal_id: Mapped[int | None] = mapped_column(ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    reviewed_task_version: Mapped[int] = mapped_column(Integer, nullable=False)
    brief_revision: Mapped[int] = mapped_column(Integer, nullable=False)
    artifact_revision: Mapped[int] = mapped_column(Integer, nullable=False)
    # The sealed task context at approval; an observation of the pull request leaves it unchanged.
    task_context_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    run_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    candidate_digest: Mapped[str | None] = mapped_column(String(64), nullable=True)
    commit_sha: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pr_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    hold_reason: Mapped[str] = mapped_column(String(64), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Why an operator recorded the approval as an accountable review override.
    override_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    observed_model: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_packet_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # pending until the task closes from it; closed afterwards.
    state: Mapped[str] = mapped_column(String(16), nullable=False, default="pending", server_default="pending")
    closed_task_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
