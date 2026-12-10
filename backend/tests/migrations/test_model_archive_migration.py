import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect, text

from app.services.upgrade_service import alembic_config

@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_archive_downgrade_preserves_catalog_state(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_model_archive.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            previous = ScriptDirectory.from_config(config).get_revision("20261210_0062").down_revision
            command.upgrade(config, "20261210_0062")
            db.execute(text("""
                INSERT INTO agent_model_catalog_entries
                    (key, provider, configured_model_alias, reasoning_tier, context_tier, modality_tags,
                     cost_tier, latency_tier, enabled, revision, created_at, updated_at, archived_at)
                VALUES ('retired', 'example', 'example', 1, 'small', '[]', 'low', 'fast',
                        false, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """))
            db.commit()
            with pytest.raises(RuntimeError, match="Preserve their archive state"):
                command.downgrade(config, previous)
            db.rollback()
            db.execute(text("UPDATE agent_model_catalog_entries SET archived_at = NULL"))
            db.commit()
            command.downgrade(config, previous)
            columns = inspect(db).get_columns("agent_model_catalog_entries")
            assert "archived_at" not in {column["name"] for column in columns}
    finally:
        engine.dispose()


@pytest.mark.parametrize("dialect", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
])
def test_archived_binding_prevents_lossy_downgrade(dialect, request, tmp_path, configure_database):
    from sqlalchemy.orm import Session

    from app.models.agent import AgentModelBinding
    from app.utils.time import utc_now
    from tests.test_model_catalog_cleanup import model

    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_model_binding_archive.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, "20261210_0063")
            with Session(db) as session:
                actor_id = session.execute(text("""
                    INSERT INTO agent_actors (name, display_name, api_key_hash, created_at)
                    VALUES ('archived', 'Archived', 'archive-fixture', CURRENT_TIMESTAMP)
                    RETURNING id
                """)).scalar_one()
                entry = model("example")
                session.add(entry)
                session.flush()
                session.add(AgentModelBinding(actor_id=actor_id, model_catalog_id=entry.id,
                                              enabled=False, archived_at=utc_now()))
                session.commit()
            with pytest.raises(RuntimeError, match="Preserve their archive state"):
                command.downgrade(config, "20261210_0062")
            db.rollback()
            db.execute(text("UPDATE agent_model_bindings SET archived_at = NULL"))
            db.commit()
            command.downgrade(config, "20261210_0062")
            assert "archived_at" not in {col["name"] for col in inspect(db).get_columns("agent_model_bindings")}
    finally:
        engine.dispose()
