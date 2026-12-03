"""Keep the harness sessions a run declares after its first, in order.

A run's first declared session stays in ``agent_runs.harness_kind`` and
``harness_session_id``; existing runs keep it there unchanged. Rows for later
sessions name the run instead of an assignment.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0043"
down_revision = "20261202_0042"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("agent_harness_sessions") as batch:
        # A run without a task (legacy unbound run) can declare sessions too.
        batch.alter_column("task_id", existing_type=sa.Integer(), nullable=True)
        batch.add_column(sa.Column("run_id", sa.Integer(), nullable=True))
        batch.create_foreign_key("fk_agent_harness_sessions_run_id", "agent_runs", ["run_id"], ["id"],
                                 ondelete="CASCADE")
        batch.create_unique_constraint("uq_agent_harness_sessions_run_pair",
                                       ["run_id", "harness_kind", "harness_session_id"])
        batch.create_unique_constraint("uq_agent_harness_sessions_run_position", ["run_id", "position"])
        batch.create_check_constraint(
            "ck_agent_harness_sessions_owner",
            "(assignment_id IS NULL AND run_id IS NOT NULL) OR (assignment_id IS NOT NULL AND run_id IS NULL)",
        )
        batch.create_index("ix_agent_harness_sessions_run_id", ["run_id"])


def downgrade():
    # An older server has nowhere to keep a run's later sessions.
    connection = op.get_bind()
    table = sa.table("agent_harness_sessions", sa.column("run_id"))
    if connection.scalar(sa.select(sa.literal(1)).select_from(table).where(table.c.run_id.is_not(None)).limit(1)):
        raise RuntimeError("Runs have declared later harness sessions; export them before downgrading.")
    with op.batch_alter_table("agent_harness_sessions") as batch:
        batch.drop_index("ix_agent_harness_sessions_run_id")
        batch.drop_constraint("ck_agent_harness_sessions_owner", type_="check")
        batch.drop_constraint("uq_agent_harness_sessions_run_position", type_="unique")
        batch.drop_constraint("uq_agent_harness_sessions_run_pair", type_="unique")
        batch.drop_constraint("fk_agent_harness_sessions_run_id", type_="foreignkey")
        batch.drop_column("run_id")
        batch.alter_column("task_id", existing_type=sa.Integer(), nullable=False)
