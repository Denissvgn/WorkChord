"""An owner's approval of a task, recorded by an operator or the project's PM agent.

Agents cannot post discussion comments, so an owner's approval given outside
WorkChord (for example of a design) is recorded here, attributed both to the
person who approved and to whoever recorded it on the owner's instruction, with
the recorder's reason. The record is advisory: it never resolves, closes or
accepts work and never counts as an independent review. When a task's brief
names the owner's approval as a start gate, work that depends on the task starts
only once an approval is recorded.

``recorded_by_kind`` says who recorded it: ``person`` (a signed-in workspace owner
or operator), ``operator_key`` (the operator API key), ``local_operator`` (a
trusted-local browser with confirmed admin access) or ``pm_agent`` (the project's
PM agent).
"""

from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time import UTCDateTime, utc_now


RECORDER_KINDS = ("person", "operator_key", "local_operator", "pm_agent")


class TaskApproval(Base):
    __tablename__ = "task_approvals"
    __table_args__ = (
        CheckConstraint("recorded_by_kind IN ('person', 'operator_key', 'local_operator', 'pm_agent')",
                        name="ck_task_approvals_recorded_by_kind"),
        # A PM agent's record names its actor; a person's names their principal.
        CheckConstraint("recorded_by_kind <> 'pm_agent' OR recorded_by_actor_id IS NOT NULL",
                        name="ck_task_approvals_agent_recorder"),
        CheckConstraint("recorded_by_kind <> 'person' OR recorded_by_principal_id IS NOT NULL",
                        name="ck_task_approvals_person_recorder"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    # Who approved: always named, and linked to their principal when they have one.
    approver_name: Mapped[str] = mapped_column(String(255), nullable=False)
    approver_principal_id: Mapped[int | None] = mapped_column(ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    approved_on: Mapped[date] = mapped_column(Date, nullable=False)
    # The task as it was when the approval was recorded.
    task_version: Mapped[int] = mapped_column(Integer, nullable=False)
    brief_revision: Mapped[int] = mapped_column(Integer, nullable=False)
    artifact_revision: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Why the recorder recorded it (the command reason).
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_by_kind: Mapped[str] = mapped_column(String(16), nullable=False)
    recorded_by_principal_id: Mapped[int | None] = mapped_column(ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    recorded_by_actor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # The recorder's display name when it was recorded; none for the operator key and a trusted-local browser.
    recorded_by_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
