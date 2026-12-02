"""Keep an independent approval while the delivery pull request waits to merge."""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0046"
down_revision = "20261128_0036"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "task_merge_approvals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assignment_id", sa.Integer(), sa.ForeignKey("agent_task_assignments.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=False),
        sa.Column("principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("reviewed_task_version", sa.Integer(), nullable=False),
        sa.Column("brief_revision", sa.Integer(), nullable=False),
        sa.Column("artifact_revision", sa.Integer(), nullable=False),
        sa.Column("task_context_digest", sa.String(length=64), nullable=False),
        sa.Column("run_id", sa.Integer(), nullable=True),
        sa.Column("candidate_digest", sa.String(length=64), nullable=True),
        sa.Column("commit_sha", sa.String(length=64), nullable=True),
        sa.Column("pr_url", sa.String(length=1024), nullable=True),
        sa.Column("hold_reason", sa.String(length=64), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("evidence", sa.JSON(), nullable=False),
        sa.Column("observed_model", sa.String(length=255), nullable=True),
        sa.Column("reviewed_packet_sha256", sa.String(length=64), nullable=True),
        sa.Column("state", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("closed_task_version", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_task_merge_approvals_task_id", "task_merge_approvals", ["task_id"])
    op.create_index("ix_task_merge_approvals_assignment_id", "task_merge_approvals", ["assignment_id"])


def downgrade() -> None:
    table = sa.table("task_merge_approvals", sa.column("id"))
    if op.get_bind().scalar(sa.select(table.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard recorded merge approvals.")
    op.drop_index("ix_task_merge_approvals_assignment_id", table_name="task_merge_approvals")
    op.drop_index("ix_task_merge_approvals_task_id", table_name="task_merge_approvals")
    op.drop_table("task_merge_approvals")
