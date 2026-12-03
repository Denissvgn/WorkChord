"""Insert iterations using the schema shared by the historical revisions."""

from sqlalchemy import Column, Date, Integer, MetaData, String, Table


legacy_iterations = Table(
    "iterations", MetaData(),
    Column("id", Integer, primary_key=True),
    Column("name", String),
    Column("revision", Integer),
    Column("start_date", Date),
    Column("end_date", Date),
    Column("calendar_id", Integer),
    Column("project_id", Integer),
)


def insert_legacy_iteration(db, **values):
    values.setdefault("revision", 1)
    return db.execute(legacy_iterations.insert().values(**values))
