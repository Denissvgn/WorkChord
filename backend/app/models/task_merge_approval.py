"""An independent approval recorded while the work's delivery pull request is not yet merged.

The reviewer's pass for the exact submitted candidate is kept here without
closing the task. Once WorkChord observes a provider-confirmed merge of that
same candidate into the intended target, the reviewer closes the task from this
receipt. A receipt whose task context changed after the approval is stale and
can never close the task.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time import UTCDateTime, utc_now


class TaskMergeApproval(Base):
    __tablename__ = "task_merge_approvals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("agent_task_assignments.id", ondelete="CASCADE"), index=True)
    actor_id: Mapped[int] = mapped_column(Integer, nullable=False)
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
    evidence: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    observed_model: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_packet_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # pending until the reviewer closes the task from it; closed afterwards.
    state: Mapped[str] = mapped_column(String(16), nullable=False, default="pending", server_default="pending")
    closed_task_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
