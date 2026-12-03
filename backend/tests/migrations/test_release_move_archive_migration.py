"""Release archive provenance and move history upgrade a populated database and roll back without loss."""

import importlib
from datetime import date, datetime, timezone

import pytest
from alembic import command
from sqlalchemy import MetaData, Table, create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models.project import Project
from app.models.release import ReleaseHistoryEntry
from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261202_0040_release_move_archive")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision
ARCHIVE_COLUMNS = {"archived_at", "archive_reason", "archived_by_principal_id", "superseded_by_release_id"}


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_release_archive_migration_keeps_releases_live_and_refuses_losing_history(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_release_archive_upgrade.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    history = ReleaseHistoryEntry.__table__
    now = datetime(2026, 12, 2, tzinfo=timezone.utc)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            projects = [db.execute(Project.__table__.insert().values(name=name)).inserted_primary_key[0]
                        for name in ("Source", "Destination")]
            legacy = Table("releases", MetaData(), autoload_with=db)
            common = dict(version="3.2.0", target_date=date(2026, 11, 28), description="Notes",
                          created_at=now, updated_at=now)
            canceled = db.execute(legacy.insert().values(project_id=projects[0], name="Original", status="canceled",
                                                         **common)).inserted_primary_key[0]
            live = db.execute(legacy.insert().values(project_id=projects[1], name="Replacement", status="building",
                                                     **common)).inserted_primary_key[0]
            db.commit()
            before = db.execute(select(legacy).order_by(legacy.c.id)).mappings().all()
            for attempt in range(2):
                command.upgrade(config, CURRENT)
                # Keep the upgraded schema when a refused write below rolls its transaction back.
                db.commit()
                upgraded = Table("releases", MetaData(), autoload_with=db)
                rows = db.execute(select(upgraded).order_by(upgraded.c.id)).mappings().all()
                # Every existing release stays live, with every stored value unchanged.
                assert [{key: row[key] for key in before[0]} for row in rows] == [dict(row) for row in before]
                assert all(row[column] is None for row in rows for column in ARCHIVE_COLUMNS)
                checks = {check["name"] for check in inspect(db).get_check_constraints("releases")}
                assert {"ck_releases_status", "ck_releases_archive_provenance", "ck_releases_not_self_superseded"} <= checks
                # An archive without a reason is refused by the schema too.
                with pytest.raises(IntegrityError):
                    db.execute(upgraded.update().where(upgraded.c.id == canceled).values(archived_at=now))
                db.rollback()
                db.execute(upgraded.update().where(upgraded.c.id == canceled).values(
                    archived_at=now, archive_reason="Duplicate", superseded_by_release_id=live))
                db.execute(history.insert().values(release_id=canceled, kind="archived", from_project_id=projects[0],
                                                   to_project_id=projects[0], details={}, created_at=now))
                db.commit()
                with pytest.raises(RuntimeError, match="Archived releases exist"):
                    command.downgrade(config, PREVIOUS)
                db.rollback()
                db.execute(upgraded.update().where(upgraded.c.id == canceled).values(
                    archived_at=None, archive_reason=None, superseded_by_release_id=None))
                db.commit()
                with pytest.raises(RuntimeError, match="Release history exists"):
                    command.downgrade(config, PREVIOUS)
                db.rollback()
                assert len(db.execute(select(history.c.id)).all()) == 1
                db.execute(history.delete())
                db.commit()
                if attempt == 0:
                    command.downgrade(config, PREVIOUS)
                    columns = {column["name"] for column in inspect(db).get_columns("releases")}
                    assert not columns & ARCHIVE_COLUMNS
                    assert "release_history_entries" not in inspect(db).get_table_names()
                    reverted = Table("releases", MetaData(), autoload_with=db)
                    assert [dict(row) for row in db.execute(select(reverted).order_by(reverted.c.id)).mappings()] == [
                        dict(row) for row in before]
                    db.commit()
    finally:
        engine.dispose()
