"""Preserve supplier assignments and recover their origin from the quota ledger."""

import sqlalchemy as sa
from alembic import op

revision = "20261211_0065"
down_revision = "20261210_0064"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_actors", sa.Column("supplier_account_assignment_source", sa.String(12), nullable=True))
    op.add_column("agent_actors", sa.Column("supplier_account_assigned_at", sa.DateTime(timezone=True), nullable=True))
    actors = sa.table(
        "agent_actors",
        sa.column("id", sa.Integer()),
        sa.column("supplier_account_id", sa.Integer()),
        sa.column("supplier_account_assignment_source", sa.String(12)),
    )
    ledger = sa.table(
        "supplier_quota_ledger",
        sa.column("id", sa.Integer()),
        sa.column("actor_id", sa.Integer()),
        sa.column("account_id", sa.Integer()),
        sa.column("kind", sa.String()),
        sa.column("details", sa.JSON()),
    )
    db = op.get_bind()
    remaining = dict(db.execute(
        sa.select(actors.c.id, actors.c.supplier_account_id).where(actors.c.supplier_account_id.is_not(None))
    ).tuples().all())
    if not remaining:
        return

    assignments = []
    rows = db.execute(sa.select(ledger).where(ledger.c.kind == "configuration").order_by(ledger.c.id.desc()))
    for row in rows:
        details = row.details or {}
        action = details.get("action")
        if action in ("actor_linked", "actor_link_confirmed", "actor_unlinked"):
            actor_ids = [row.actor_id]
        elif action in ("merged_from", "merged_into"):
            actor_ids = details.get("actor_ids", [])
        else:
            continue
        for actor_id in actor_ids:
            current_account = remaining.pop(actor_id, None)
            if current_account == row.account_id and action in ("actor_linked", "actor_link_confirmed", "merged_from"):
                source = "automatic" if details.get("automatic") is True else "admin"
                assignments.append({"actor_id": actor_id, "assignment_source": source})
        if not remaining:
            break
    rows.close()
    if assignments:
        db.execute(
            actors.update().where(actors.c.id == sa.bindparam("actor_id"))
            .values(supplier_account_assignment_source=sa.bindparam("assignment_source")),
            assignments,
        )


def downgrade() -> None:
    op.drop_column("agent_actors", "supplier_account_assigned_at")
    op.drop_column("agent_actors", "supplier_account_assignment_source")
