"""Alembic environment configuration."""
import logging
from contextlib import contextmanager

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import get_settings
from app.database import Base
from app.database_config import alembic_safe_url, parse_database_configuration
from app import models  # noqa: F401

config = context.config
settings = get_settings()
database_configuration = parse_database_configuration(settings)
config.set_main_option(
    "sqlalchemy.url",
    alembic_safe_url(database_configuration.sync_url),
)

target_metadata = Base.metadata


def migrate_connection(connection):
    """Own SQLite's transactional rebuild without cascading dependent references."""
    if connection.dialect.name != "sqlite":
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
        return
    if connection.connection.driver_connection.in_transaction:
        raise RuntimeError("SQLite migrations require a connection without pending writes")
    from app.database_migration.project_identity import inspect_project_identity
    inspect_project_identity(connection)
    foreign_keys = connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one()
    connection.commit()
    connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
    connection.commit()
    try:
        connection.exec_driver_sql("BEGIN IMMEDIATE")
        context.configure(connection=connection, target_metadata=target_metadata, transactional_ddl=True)
        with context.begin_transaction():
            context.run_migrations()
        if connection.exec_driver_sql("PRAGMA foreign_key_check").first() is not None:
            raise RuntimeError("Migration would leave inconsistent foreign-key references")
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.exec_driver_sql(f"PRAGMA foreign_keys={'ON' if foreign_keys else 'OFF'}")
        connection.commit()


def run_migrations_offline() -> None:
    """Run migrations in offline mode."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in online mode."""
    provided_connection = config.attributes.get("connection")
    if provided_connection is not None:
        migrate_connection(provided_connection)
        return

    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        connect_args=dict(database_configuration.connect_args),
    )

    with connectable.connect() as connection:
        migrate_connection(connection)


@contextmanager
def migration_console():
    """Provide console progress when the migration logger has no handler."""
    logger = logging.getLogger("alembic.runtime.migration")
    # Alembic installs a NullHandler even when the caller has no logging setup.
    current = logger
    while current is not None:
        if not current.propagate or any(
            not isinstance(handler, logging.NullHandler) for handler in current.handlers
        ):
            yield
            return
        current = current.parent

    if config.config_file_name is None:
        yield
        return

    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)
    handler.setFormatter(logging.Formatter("%(levelname)-5.5s [%(name)s] %(message)s"))
    previous_level = logger.level
    try:
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        yield
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous_level)
        handler.close()


with migration_console():
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
