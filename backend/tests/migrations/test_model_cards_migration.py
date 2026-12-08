"""The model card upgrade adds empty tables and its downgrade never drops stored cards silently."""

import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect, text

from app.services.upgrade_service import alembic_config

CURRENT = "20261206_0048"

_CARD = text(
    "INSERT INTO model_cards (key, name, provider, api_model_ids, weights, price_cliffs, modalities,"
    " benchmarks, domain_strengths, highlights, sources, state, revision, created_at, updated_at)"
    " VALUES ('example', 'Example', 'Example', '[]', 'closed', '[]', '[]', '[]', '[]', '[]', '[]',"
    " 'active', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
)


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_upgrade_adds_empty_card_tables_and_downgrade_refuses_to_lose_cards(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_model_cards_upgrade.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            previous = ScriptDirectory.from_config(config).get_revision(CURRENT).down_revision
            command.upgrade(config, previous)
            command.upgrade(config, CURRENT)
            assert {"model_cards", "model_card_catalog_links"} <= set(inspect(db).get_table_names())
            assert db.execute(text("SELECT count(*) FROM model_cards")).scalar_one() == 0

            db.execute(_CARD)
            db.commit()
            with pytest.raises(RuntimeError, match="export them before downgrading"):
                command.downgrade(config, previous)
            db.rollback()
            assert db.execute(text("SELECT count(*) FROM model_cards")).scalar_one() == 1

            db.execute(text("DELETE FROM model_cards"))
            db.commit()
            command.downgrade(config, previous)
            assert not {"model_cards", "model_card_catalog_links"} & set(inspect(db).get_table_names())
    finally:
        engine.dispose()


PRICE_END = "20261210_0057"


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_price_end_upgrade_checks_the_window_and_downgrade_keeps_what_cards_say(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_model_card_price_end.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            previous = ScriptDirectory.from_config(config).get_revision(PRICE_END).down_revision
            command.upgrade(config, previous)
            db.execute(_CARD)
            db.commit()
            command.upgrade(config, PRICE_END)
            assert "price_effective_until" in {column["name"] for column in inspect(db).get_columns("model_cards")}
            # The existing card keeps an open-ended price.
            assert db.execute(text("SELECT price_effective_until FROM model_cards")).scalar_one() is None

            with pytest.raises(Exception, match="ck_model_cards_price_window|CHECK constraint failed"):
                db.execute(text(
                    "UPDATE model_cards SET price_effective_date = '2026-12-10', price_effective_until = '2026-12-01'"
                ))
            db.rollback()
            db.execute(text(
                "UPDATE model_cards SET price_effective_date = '2026-12-01', price_effective_until = '2026-12-31'"
            ))
            db.commit()
            with pytest.raises(RuntimeError, match="export them before downgrading"):
                command.downgrade(config, previous)
            db.rollback()

            undated = '[{"name": "Suite", "score": 1, "unit": "percent", "source_kind": "vendor", "as_of": null}]'
            db.execute(text("UPDATE model_cards SET price_effective_until = NULL, benchmarks = :value"), {"value": undated})
            db.commit()
            with pytest.raises(RuntimeError, match="export them before downgrading"):
                command.downgrade(config, previous)
            db.rollback()

            dated = '[{"name": "Suite", "score": 1, "unit": "percent", "source_kind": "vendor", "as_of": "2026-12-01"}]'
            db.execute(text("UPDATE model_cards SET benchmarks = :value"), {"value": dated})
            db.commit()
            command.downgrade(config, previous)
            assert "price_effective_until" not in {column["name"] for column in inspect(db).get_columns("model_cards")}
            assert db.execute(text("SELECT count(*) FROM model_cards")).scalar_one() == 1
    finally:
        engine.dispose()
