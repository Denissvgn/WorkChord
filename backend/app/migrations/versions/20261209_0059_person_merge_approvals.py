"""Let a person or an operator record an approval that waits for the delivery merge.

An agent's approval keeps its review assignment and actor. A person's or an
operator's approval has neither: it names the approving principal, and an
operator's also the reason of its review override. Existing rows are agents'.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261209_0059"
down_revision = "20261208_0058"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("task_merge_approvals") as batch:
        batch.add_column(sa.Column("approver_kind", sa.String(length=16), nullable=False, server_default="agent"))
        batch.add_column(sa.Column("override_reason", sa.Text(), nullable=True))
        batch.alter_column("assignment_id", existing_type=sa.Integer(), nullable=True)
        batch.alter_column("actor_id", existing_type=sa.Integer(), nullable=True)
        batch.create_check_constraint("ck_task_merge_approvals_approver_kind",
                                      "approver_kind IN ('agent', 'person', 'operator')")
        batch.create_check_constraint("ck_task_merge_approvals_agent_identity",
                                      "approver_kind <> 'agent' OR (assignment_id IS NOT NULL AND actor_id IS NOT NULL)")
        batch.create_check_constraint("ck_task_merge_approvals_principal",
                                      "approver_kind = 'agent' OR principal_id IS NOT NULL")
        batch.create_check_constraint("ck_task_merge_approvals_override_reason",
                                      "approver_kind <> 'operator' OR override_reason IS NOT NULL")


def downgrade():
    table = sa.table("task_merge_approvals", sa.column("id"), sa.column("approver_kind"))
    if op.get_bind().scalar(sa.select(table.c.id).where(table.c.approver_kind != "agent").limit(1)) is not None:
        raise RuntimeError("Downgrading would discard merge approvals recorded by people or operators.")
    with op.batch_alter_table("task_merge_approvals") as batch:
        batch.drop_constraint("ck_task_merge_approvals_override_reason", type_="check")
        batch.drop_constraint("ck_task_merge_approvals_principal", type_="check")
        batch.drop_constraint("ck_task_merge_approvals_agent_identity", type_="check")
        batch.drop_constraint("ck_task_merge_approvals_approver_kind", type_="check")
        batch.alter_column("actor_id", existing_type=sa.Integer(), nullable=False)
        batch.alter_column("assignment_id", existing_type=sa.Integer(), nullable=False)
        batch.drop_column("override_reason")
        batch.drop_column("approver_kind")
