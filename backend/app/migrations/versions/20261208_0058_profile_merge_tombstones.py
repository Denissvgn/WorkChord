"""Let a merged profile stay as a tombstone that points to the profile it was merged into.

Additive only: two nullable columns. Every existing profile is live (nothing points
anywhere), so no row changes. SQLite adds the reference in place instead of rebuilding
the table, so the profile id sequence and every dependent row stay as they are. The
reference has no ON DELETE action: a profile cannot be deleted while a tombstone points to it,
and the check runs at the end of each statement, so deleting both together still works.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261208_0058"
down_revision = "20261208_0057"
branch_labels = None
depends_on = None

TABLE = "team_member_profiles"
FOREIGN_KEY = "fk_team_member_profiles_merged_into_profile_id"
INDEX = "ix_team_member_profiles_merged_into_profile_id"


def upgrade() -> None:
    connection = op.get_bind()
    if connection.dialect.name == "sqlite":
        # ADD COLUMN may carry a reference when its default is NULL; no table rebuild.
        op.execute(
            f"ALTER TABLE {TABLE} ADD COLUMN merged_into_profile_id INTEGER"
            f" REFERENCES {TABLE}(id)"
        )
    else:
        op.add_column(TABLE, sa.Column("merged_into_profile_id", sa.Integer(), nullable=True))
        op.create_foreign_key(FOREIGN_KEY, TABLE, TABLE, ["merged_into_profile_id"], ["id"])
    op.add_column(TABLE, sa.Column("merged_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index(INDEX, TABLE, ["merged_into_profile_id"])


def downgrade() -> None:
    # An older server has no tombstones: refuse rather than turn merged profiles back into live ones.
    connection = op.get_bind()
    merged = connection.scalar(sa.text(f"SELECT COUNT(*) FROM {TABLE} WHERE merged_into_profile_id IS NOT NULL"))
    if merged:
        raise RuntimeError("Merged profiles exist; restore the matching verified backup instead of downgrading")
    op.drop_index(INDEX, table_name=TABLE)
    if connection.dialect.name == "sqlite":
        # SQLite drops a referencing column only by rebuilding the table; keep the id sequence where it was.
        sequence = connection.scalar(sa.text("SELECT seq FROM sqlite_sequence WHERE name = :name"), {"name": TABLE})
        with op.batch_alter_table(TABLE, recreate="always", table_kwargs={"sqlite_autoincrement": True}) as batch:
            batch.drop_column("merged_at")
            batch.drop_column("merged_into_profile_id")
        if sequence is not None:
            connection.execute(sa.text("DELETE FROM sqlite_sequence WHERE name = :name"), {"name": TABLE})
            connection.execute(sa.text("INSERT INTO sqlite_sequence(name, seq) VALUES (:name, :seq)"),
                               {"name": TABLE, "seq": sequence})
    else:
        op.drop_constraint(FOREIGN_KEY, TABLE, type_="foreignkey")
        op.drop_column(TABLE, "merged_at")
        op.drop_column(TABLE, "merged_into_profile_id")
