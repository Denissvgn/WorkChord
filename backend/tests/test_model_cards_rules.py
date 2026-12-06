"""Model card rules that span a batch or several fields."""

from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.main import app as main_app
from tests.test_model_cards import ADMIN_KEY, CARDS, READER_KEY, _card, _client, _create, _headers, _setup


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_import_dry_run_matches_the_real_import_when_a_batch_moves_a_catalog_key(db_session: AsyncSession) -> None:
    await _setup(db_session, "example.large.high")
    client = await _client(main_app, db_session)
    try:
        assert (await _create(client, _card("holder", catalog_keys=["example.large.high"]), "move-1")).status_code == 201
        # The first card lets go of the key; the second takes it.
        batch = [_card("holder", catalog_keys=[]), _card("taker", name="Taker", catalog_keys=["example.large.high"])]
        dry = (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "move-2"), json={"dry_run": True, "cards": batch})).json()
        assert (dry["created"], dry["updated"], dry["refused"]) == (["taker"], ["holder"], [])
        real = (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "move-3"), json={"cards": batch})).json()
        assert (real["created"], real["updated"], real["refused"]) == (dry["created"], dry["updated"], dry["refused"])
        entry = (await client.get("/api/agent/model-catalog/example.large.high", headers=_headers(READER_KEY))).json()
        assert [card["key"] for card in entry["model_cards"]] == ["taker"]

        # Taking the key before it is released is refused the same way by both modes.
        reverse = [_card("holder", catalog_keys=["example.large.high"]), _card("taker", name="Taker", catalog_keys=[])]
        outcomes = []
        for dry_run, command_key in ((True, "move-4"), (False, "move-5")):
            report = (
                await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, command_key), json={"dry_run": dry_run, "cards": reverse})
            ).json()
            outcomes.append((report["created"], report["updated"], [item["code"] for item in report["refused"]]))
        assert outcomes[0] == outcomes[1]
        assert outcomes[0][2] == ["model_card_catalog_key_in_use"]
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_patch_that_breaks_a_cross_field_rule_is_a_422_naming_the_field(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        assert (await _create(client, _card(), "cross-1")).status_code == 201
        too_long = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "cross-2"), json={"expected_revision": 1, "max_output_tokens": 2_000_000}
        )
        assert too_long.status_code == 422, too_long.text
        assert [item["loc"] for item in too_long.json()["detail"]] == [["body", "max_output_tokens"]]
        assert "Example Large" not in too_long.text and "input_value" not in too_long.text
        no_licence = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "cross-3"), json={"expected_revision": 1, "weights": "open"}
        )
        assert no_licence.status_code == 422
        assert no_licence.json()["detail"][0]["loc"] == ["body", "license"]
        assert (await client.get(f"{CARDS}/example-large", headers=_headers(READER_KEY))).json()["revision"] == 1
        ok = await client.patch(
            f"{CARDS}/example-large",
            headers=_headers(ADMIN_KEY, "cross-4"),
            json={"expected_revision": 1, "weights": "open", "license": "Apache-2.0"},
        )
        assert ok.status_code == 200, ok.text
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()
