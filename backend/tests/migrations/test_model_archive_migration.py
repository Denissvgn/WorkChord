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
