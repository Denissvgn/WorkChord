"""Real-server smoke for create, migrate, exercise, and drop lifecycle."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool


MIGRATIONS = Path(__file__).parent / "fixtures/postgresql_migrations"


@pytest.mark.postgresql
@pytest.mark.integration
@pytest.mark.destructive
@pytest.mark.allow_network
def test_postgresql_database_lifecycle_from_empty_database(postgres_database) -> None:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    config.set_main_option("sqlalchemy.url", postgres_database.url)
    command.upgrade(config, "head")

    engine = create_engine(postgres_database.url, poolclass=NullPool)
    try:
        with engine.begin() as connection:
            assert connection.execute(text("SELECT count(*) FROM alembic_version")).scalar_one() == 1
            connection.execute(
                text(
                    "INSERT INTO wave0_database_probe (id, value) "
                    "VALUES (1, 'postgresql-real-server')"
                )
            )
        with engine.connect() as connection:
            assert connection.execute(
                text("SELECT value FROM wave0_database_probe WHERE id = 1")
            ).scalar_one() == "postgresql-real-server"
            assert connection.execute(text("SHOW timezone")).scalar_one() in {
                "UTC",
                "Etc/UTC",
            }
            assert connection.execute(text("SHOW search_path")).scalar_one().replace(
                " ", ""
            ) == "workchord,pg_catalog"
    finally:
        engine.dispose()



@pytest.mark.postgresql
@pytest.mark.integration
@pytest.mark.destructive
@pytest.mark.allow_network
def test_a_schema_database_is_an_empty_contract_shaped_copy_of_the_mapped_schema(
    postgres_schema_database,
) -> None:
    from app.database import Base

    assert postgres_schema_database.encoding == "UTF8"
    assert postgres_schema_database.locale == "PG_UNICODE_FAST"
    assert postgres_schema_database.role_search_path.replace(" ", "") == "workchord,pg_catalog"
    assert postgres_schema_database.default_table_privileges == ("DELETE", "INSERT", "SELECT", "UPDATE")
    engine = create_engine(postgres_schema_database.url, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            tables = set(connection.execute(text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'workchord'"
            )).scalars())
            assert tables == {table.name for table in Base.metadata.sorted_tables}
            assert connection.execute(text("SELECT count(*) FROM tasks")).scalar_one() == 0
            assert connection.execute(text("SHOW timezone")).scalar_one() in {"UTC", "Etc/UTC"}
            assert connection.execute(
                text("SELECT has_table_privilege(:role, 'workchord.tasks', 'INSERT')"),
                {"role": postgres_schema_database.runtime_role},
            ).scalar_one() is True
    finally:
        engine.dispose()


@pytest.mark.postgresql
@pytest.mark.integration
@pytest.mark.destructive
@pytest.mark.allow_network
def test_template_copies_are_isolated_and_drop_the_shared_role_with_the_last_database() -> None:
    import os

    from tests.support import PostgresTestDatabaseManager, UnsafeDatabaseTarget

    admin_url = os.environ.get("POSTGRES_ADMIN_URL")
    if not admin_url:
        pytest.skip("POSTGRES_ADMIN_URL is required for PostgreSQL integration tests")
    manager = PostgresTestDatabaseManager(admin_url, deployment_environment="test")
    admin = create_engine(admin_url, poolclass=NullPool)

    def role_exists(role: str) -> bool:
        with admin.connect() as connection:
            return connection.execute(
                text("SELECT count(*) FROM pg_roles WHERE rolname = :role"), {"role": role}
            ).scalar_one() == 1

    try:
        template = manager.create()
        engine = create_engine(template.url, poolclass=NullPool)
        with engine.begin() as connection:
            connection.execute(text("CREATE TABLE probe (id int PRIMARY KEY)"))
        engine.dispose()
        first = manager.create(template=template.name)
        second = manager.create(template=template.name)
        assert first.runtime_role == second.runtime_role == template.runtime_role

        engine = create_engine(first.url, poolclass=NullPool)
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO probe VALUES (1)"))
        engine.dispose()
        engine = create_engine(second.url, poolclass=NullPool)
        with engine.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM probe")).scalar_one() == 0
        engine.dispose()

        with pytest.raises(UnsafeDatabaseTarget, match="not owned"):
            PostgresTestDatabaseManager(admin_url, deployment_environment="test").create(
                template=template.name
            )

        manager.drop(template)
        manager.drop(first)
        assert role_exists(template.runtime_role)
        manager.drop(second)
        assert not role_exists(template.runtime_role)
    finally:
        manager.cleanup()
        admin.dispose()
