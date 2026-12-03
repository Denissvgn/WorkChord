"""Release deployment history migrates reversibly on a populated store and never drops recorded events."""

from datetime import datetime, timezone

import pytest
from alembic import command
from sqlalchemy import MetaData, Table, create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models.project import Project
from app.services.upgrade_service import alembic_config

PREVIOUS, CURRENT = "20261128_0035", "20261202_0041"


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_deployment_history_keeps_releases_and_refuses_losing_events(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_release_deployments.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            releases = Table("releases", MetaData(), autoload_with=db)
            project = db.execute(Project.__table__.insert().values(name="Kernel")).inserted_primary_key[0]
            stamp = datetime(2026, 11, 20, tzinfo=timezone.utc)
            release = db.execute(releases.insert().values(
                project_id=project, name="1.0.0", status="shipped", environment="production",
                created_at=stamp, updated_at=stamp)).inserted_primary_key[0]
            db.commit()
            for attempt in range(2):
                command.upgrade(config, CURRENT)
                deployments = Table("release_deployments", MetaData(), autoload_with=db)
                assert db.execute(select(deployments)).all() == []
                assert db.execute(select(releases.c.name, releases.c.status, releases.c.environment)).all() == [
                    ("1.0.0", "shipped", "production")]
                row = dict(release_id=release, project_id=project, deployment_key="k" * 64, environment="production",
                           source_revision="a" * 40, deployed_at=datetime(2026, 11, 25, tzinfo=timezone.utc),
                           downtime_seconds=30, recovery_point_reference="pitr:2026-11-25T00:00:00Z",
                           acceptance_decision="accepted", receipt_digest="1" * 64, recorded_via="rest",
                           created_at=datetime(2026, 11, 25, tzinfo=timezone.utc))
                db.execute(deployments.insert().values(**row))
                db.commit()
                # One event per deployment identity of a release.
                with pytest.raises(IntegrityError):
                    db.execute(deployments.insert().values(**row))
                db.rollback()
                # An accepted deployment names its receipt digest.
                with pytest.raises(IntegrityError):
                    db.execute(deployments.insert().values(**{**row, "deployment_key": "m" * 64, "receipt_digest": None}))
                db.rollback()
                with pytest.raises(RuntimeError, match="export them before downgrading"):
                    command.downgrade(config, PREVIOUS)
                db.rollback()
                assert len(db.execute(select(deployments)).all()) == 1
                db.execute(deployments.delete())
                db.commit()
                if attempt == 0:
                    command.downgrade(config, PREVIOUS)
                    assert not inspect(db).has_table("release_deployments")
                    db.commit()
    finally:
        engine.dispose()
