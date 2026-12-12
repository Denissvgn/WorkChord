"""Batch changes for team and planning links, preserving retired SQLite IDs."""
from contextlib import contextmanager

from alembic import op
import sqlalchemy as sa


@contextmanager
def alter_links(table: str):
    # SQLite reflection needs table-level foreign keys to retain ON DELETE.
    # env.py runs the rebuild transactionally and checks child references.
    db = op.get_bind()
    preserve_ids = db.dialect.name == "sqlite" and table in ("projects", "tasks")
    sequence = None
    if preserve_ids:
        sequence = db.scalar(sa.text("SELECT seq FROM sqlite_sequence WHERE name=:name"), {"name": table})
    with op.batch_alter_table(table, table_kwargs={"sqlite_autoincrement": preserve_ids}) as batch:
        yield batch
    if sequence is not None:
        db.execute(sa.text("DELETE FROM sqlite_sequence WHERE name=:name"), {"name": table})
        db.execute(sa.text("INSERT INTO sqlite_sequence(name, seq) VALUES (:name, :seq)"),
                   {"name": table, "seq": sequence})
