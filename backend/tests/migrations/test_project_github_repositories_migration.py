"""The repository mapping table upgrades a populated database, enforces one project per repository, and rolls back."""

import importlib

import pytest
from alembic import command
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models.github import ProjectGitHubRepository
from app.models.project import Project
from app.services.upgrade_service import alembic_config
from app.utils.time import utc_now

MIGRATION = importlib.import_module("app.migrations.versions.20261202_0045_project_github_repositories")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_repository_mapping_upgrades_enforces_one_project_per_repository_and_rolls_back(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_repository_mapping.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    table = ProjectGitHubRepository.__table__
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            projects = [db.execute(Project.__table__.insert().values(name=name)).inserted_primary_key[0]
                        for name in ("Source", "Destination")]
            db.commit()
            assert "project_github_repositories" not in inspect(db).get_table_names()
            for attempt in range(2):
                command.upgrade(config, CURRENT)
                assert db.execute(select(table)).all() == []
                db.execute(table.insert().values(project_id=projects[0], repo_full_name="Example-Org/Repo",
                                                 repo_key="example-org/repo", created_at=utc_now()))
                db.commit()
                with pytest.raises(IntegrityError):
                    db.execute(table.insert().values(project_id=projects[1], repo_full_name="example-org/repo",
                                                     repo_key="example-org/repo", created_at=utc_now()))
                db.rollback()
                command.downgrade(config, PREVIOUS)
                assert "project_github_repositories" not in inspect(db).get_table_names()
                assert db.execute(select(Project.id).order_by(Project.id)).scalars().all() == projects
    finally:
        engine.dispose()
