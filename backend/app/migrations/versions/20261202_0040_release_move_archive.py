"""Record release archive provenance and the history of moves between projects."""

from alembic import op
import sqlalchemy as sa



revision = "20261202_0040"
down_revision = "20261202_0046"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Every existing release stays live: no archive provenance, unchanged status.
    with op.batch_alter_table("releases") as batch:
        batch.add_column(sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("archive_reason", sa.Text(), nullable=True))
        batch.add_column(sa.Column("archived_by_principal_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("superseded_by_release_id", sa.Integer(), nullable=True))
        batch.create_foreign_key(
            "fk_releases_archived_by_principal", "principals", ["archived_by_principal_id"], ["id"], ondelete="SET NULL",
        )
        batch.create_foreign_key(
            "fk_releases_superseded_by_release", "releases", ["superseded_by_release_id"], ["id"], ondelete="SET NULL",
        )
        batch.create_check_constraint(
            "ck_releases_archive_provenance",
            "(archived_at IS NULL AND archive_reason IS NULL AND superseded_by_release_id IS NULL)"
            " OR (archived_at IS NOT NULL AND archive_reason IS NOT NULL)",
        )
        batch.create_check_constraint(
            "ck_releases_not_self_superseded",
            "superseded_by_release_id IS NULL OR superseded_by_release_id <> id",
        )
    op.create_table(
        "release_history_entries",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("release_id", sa.Integer(), sa.ForeignKey("releases.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(32), nullable=False),
        sa.Column("from_project_id", sa.Integer(), nullable=True),
        sa.Column("to_project_id", sa.Integer(), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("recorded_by_principal_id", sa.Integer(),
                  sa.ForeignKey("principals.id", ondelete="SET NULL"), nullable=True),
        sa.Column("recorded_by_actor_id", sa.Integer(),
                  sa.ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True),
        sa.Column("source", sa.String(32), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("kind IN ('moved', 'archived')", name="ck_release_history_entries_kind"),
    )
    op.create_index("ix_release_history_entries_release_id", "release_history_entries", ["release_id", "id"])


def downgrade() -> None:
    # An older server cannot tell an archived duplicate from a live release, and
    # would drop the record of moves; refuse rather than lose either silently.
    connection = op.get_bind()
    releases = sa.table("releases", sa.column("archived_at"))
    history = sa.table("release_history_entries", sa.column("id"))
    if connection.scalar(sa.select(sa.literal(1)).select_from(releases).where(releases.c.archived_at.is_not(None)).limit(1)):
        raise RuntimeError("Archived releases exist; export them before downgrading.")
    if connection.scalar(sa.select(sa.literal(1)).select_from(history).limit(1)):
        raise RuntimeError("Release history exists; export it before downgrading.")
    op.drop_index("ix_release_history_entries_release_id", table_name="release_history_entries")
    op.drop_table("release_history_entries")
    with op.batch_alter_table("releases") as batch:
        batch.drop_constraint("ck_releases_not_self_superseded", type_="check")
        batch.drop_constraint("ck_releases_archive_provenance", type_="check")
        batch.drop_constraint("fk_releases_superseded_by_release", type_="foreignkey")
        batch.drop_constraint("fk_releases_archived_by_principal", type_="foreignkey")
        batch.drop_column("superseded_by_release_id")
        batch.drop_column("archived_by_principal_id")
        batch.drop_column("archive_reason")
        batch.drop_column("archived_at")
