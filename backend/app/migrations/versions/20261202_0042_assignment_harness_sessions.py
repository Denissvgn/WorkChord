"""Keep the harness sessions an actor declares for an assignment, in order."""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0042"
down_revision = "20261202_0041"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "agent_harness_sessions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assignment_id", sa.Integer(),
                  sa.ForeignKey("agent_task_assignments.id", ondelete="CASCADE"), nullable=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("harness_kind", sa.String(40), nullable=False),
        sa.Column("harness_session_id", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("assignment_id", "harness_kind", "harness_session_id",
                            name="uq_agent_harness_sessions_assignment_pair"),
        sa.UniqueConstraint("assignment_id", "position", name="uq_agent_harness_sessions_assignment_position"),
        sa.CheckConstraint("position >= 1", name="ck_agent_harness_sessions_position"),
    )
    op.create_index("ix_agent_harness_sessions_task_id", "agent_harness_sessions", ["task_id"])
    op.create_index("ix_agent_harness_sessions_assignment_id", "agent_harness_sessions", ["assignment_id"])
    op.create_index("ix_agent_harness_sessions_harness_session_id", "agent_harness_sessions",
                    ["harness_session_id"])


def downgrade():
    op.drop_table("agent_harness_sessions")
