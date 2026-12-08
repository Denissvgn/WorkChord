"""Record an owner's approval of a task, attributed to its recorder.

An operator or the project's PM agent records the approval on the owner's
instruction with a reason. It is advisory and never accepts work; a brief can
name it as a start gate for the task's dependants.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261209_0060"
down_revision = "20261209_0059"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "task_approvals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("approver_name", sa.String(length=255), nullable=False),
        sa.Column("approver_principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("approved_on", sa.Date(), nullable=False),
        sa.Column("task_version", sa.Integer(), nullable=False),
        sa.Column("brief_revision", sa.Integer(), nullable=False),
        sa.Column("artifact_revision", sa.Integer(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("recorded_by_kind", sa.String(length=16), nullable=False),
        sa.Column("recorded_by_principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("recorded_by_actor_id", sa.Integer(), nullable=True),
        sa.Column("recorded_by_name", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("recorded_by_kind IN ('person', 'operator_key', 'local_operator', 'pm_agent')",
                           name="ck_task_approvals_recorded_by_kind"),
        sa.CheckConstraint("recorded_by_kind <> 'pm_agent' OR recorded_by_actor_id IS NOT NULL",
                           name="ck_task_approvals_agent_recorder"),
        sa.CheckConstraint("recorded_by_kind <> 'person' OR recorded_by_principal_id IS NOT NULL",
                           name="ck_task_approvals_person_recorder"),
    )
    op.create_index("ix_task_approvals_task_id", "task_approvals", ["task_id"])


def downgrade() -> None:
    table = sa.table("task_approvals", sa.column("id"))
    if op.get_bind().scalar(sa.select(table.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard recorded owner approvals.")
    op.drop_index("ix_task_approvals_task_id", table_name="task_approvals")
    op.drop_table("task_approvals")
