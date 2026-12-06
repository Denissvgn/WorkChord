"""The static admin key as a break-glass credential: its use is visible, and it lets
the first signed-in person claim the workspace once while nobody administers it."""

from datetime import timedelta
import logging

import pytest
from sqlalchemy import select

from app.models.identity import CommandAudit, Principal, WorkspaceAuthorityState, WorkspaceMembership
from app.services.admin_key_usage import admin_key_client_kind
from app.utils.time import as_utc, utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)
from tests.test_workspace_admin_authority import ADMIN_KEY, client, key_client, set_role


BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"


@pytest.mark.parametrize("user_agent, kind", [
    ("python-httpx/0.28.1", "cli"),
    ("WorkChord-CLI/1.14", "cli"),
    ("curl/8.7.1", "script"),
    ("Wget/1.21.4", "script"),
    (BROWSER, "browser"),
    ("python-requests/2.32", "other"),
    ("", "other"),
    (None, "other"),
])
def test_client_kind_comes_from_the_user_agent(user_agent, kind):
    assert admin_key_client_kind(user_agent) == kind


async def key_state(factory):
    async with factory() as db:
        state = await db.get(WorkspaceAuthorityState, 1)
        return state.admin_key_last_used_at, state.admin_key_last_client


async def backdate_key_use(factory, seconds):
    async with factory() as db:
        state = await db.get(WorkspaceAuthorityState, 1)
        state.admin_key_last_used_at = utc_now() - timedelta(seconds=seconds)
        await db.commit()


async def test_key_use_is_recorded_throttled_and_readable_by_admins(managed_store):
    factory, _, tokens, ids = managed_store
    assert await key_state(factory) == (None, None)
    async with key_client(**{"User-Agent": "python-httpx/0.28.1"}) as cli:
        assert (await cli.get("/api/auth/principals")).status_code == 200
    first_used, kind = await key_state(factory)
    assert first_used is not None and kind == "cli"

    # Within a minute, the same kind of client does not rewrite the record.
    async with key_client(**{"User-Agent": "python-httpx/0.28.1"}) as cli:
        assert (await cli.get("/api/auth/principals")).status_code == 200
    assert await key_state(factory) == (first_used, "cli")

    # A different kind of client is written at once, even when its request is refused afterwards.
    async with key_client(**{"User-Agent": BROWSER}) as browser:
        assert (await browser.get("/api/agent/runs/999999")).status_code == 404
    browser_used, kind = await key_state(factory)
    assert kind == "browser" and as_utc(browser_used) >= as_utc(first_used)

    # After a minute, the same kind of client is written again.
    await backdate_key_use(factory, 120)
    stale, _ = await key_state(factory)
    async with key_client(**{"User-Agent": BROWSER}) as browser:
        assert (await browser.get("/api/auth/me")).status_code == 200
    refreshed, kind = await key_state(factory)
    assert kind == "browser" and as_utc(refreshed) > as_utc(stale)

    await set_role(factory, ids[0], "operator")
    async with client(tokens[0]) as admin:
        usage = await admin.get("/api/auth/admin-key-usage")
    assert usage.status_code == 200, usage.text
    assert usage.headers["cache-control"] == "no-store"
    body = usage.json()
    assert set(body) == {"configured", "last_used_at", "last_client"}
    assert body["configured"] is True and body["last_client"] == "browser" and body["last_used_at"]
    assert ADMIN_KEY not in usage.text
    async with key_client() as key:
        assert (await key.get("/api/auth/admin-key-usage")).status_code == 200


@pytest.mark.parametrize("role", [None, "member"])
async def test_non_admins_cannot_read_key_usage(managed_store, role):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], role)
    async with client(tokens[0]) as person:
        result = await person.get("/api/auth/admin-key-usage")
    assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"


async def test_an_invalid_key_records_nothing(managed_store):
    factory, *_ = managed_store
    async with client(**{"X-Admin-API-Key": "not-the-key"}) as stranger:
        assert (await stranger.get("/api/auth/principals")).status_code == 401
    assert await key_state(factory) == (None, None)


async def test_key_use_is_not_written_behind_the_maintenance_fence(managed_store, monkeypatch):
    from app.config import get_settings
    from app.services.admin_key_usage import record_admin_key_use
    factory, *_ = managed_store
    monkeypatch.setenv("MAINTENANCE_MODE", "read-only-maintenance")
    get_settings.cache_clear()
    async with factory() as db:
        await record_admin_key_use(db, "curl/8.7.1")
    assert await key_state(factory) == (None, None)


def claim(person, key=ADMIN_KEY):
    return person.post("/api/auth/admin-claim", json={"admin_key": key})


async def claim_audits(factory):
    async with factory() as db:
        return (await db.scalars(select(CommandAudit).where(CommandAudit.action == "workspace_admin_claimed")
                                 .order_by(CommandAudit.id))).all()


async def test_first_signed_in_person_claims_the_workspace_once(managed_store, caplog):
    caplog.set_level(logging.DEBUG)
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "member")
    async with client(tokens[0], csrf="csrf-0", **{"User-Agent": BROWSER}) as first, \
            client(tokens[1], csrf="csrf-1") as second:
        claimed = await claim(first)
        assert claimed.status_code == 200, claimed.text
        assert claimed.json() == {"claimed": True, "principal_id": ids[0], "role": "owner"}
        assert claimed.headers["cache-control"] == "no-store"
        assert (await first.get("/api/auth/me")).json()["admin"] is True
        for person in (second, first):
            again = await claim(person)
            assert again.status_code == 409, again.text
            assert again.json()["detail"]["code"] == "admin_already_present"
    async with factory() as db:
        system = (await db.get(WorkspaceAuthorityState, 1)).operator_principal_id
        membership = await db.get(WorkspaceMembership, ids[0])
        assert membership.role == "owner" and membership.granted_by_principal_id == system and membership.granted_at
        assert await db.get(WorkspaceMembership, ids[1]) is None
        state = await db.get(WorkspaceAuthorityState, 1)
        assert state.bootstrap_principal_id == ids[0]
        assert state.admin_key_last_client == "browser"
    audits = await claim_audits(factory)
    assert [(row.principal_id, row.source, row.details) for row in audits] == [
        (ids[0], "rest", {"principal_id": ids[0], "role": "owner", "previous_role": "member", "bootstrap_principal_set": True})]
    assert ADMIN_KEY not in str([(row.reason, row.details) for row in audits])
    assert ADMIN_KEY not in caplog.text


@pytest.mark.parametrize("holder_role", ["owner", "operator"])
async def test_claim_is_refused_while_a_person_administers_the_workspace(managed_store, holder_role):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[1], holder_role)
    async with client(tokens[0], csrf="csrf-0") as person:
        result = await claim(person)
    assert result.status_code == 409 and result.json()["detail"]["code"] == "admin_already_present"
    async with factory() as db:
        assert await db.get(WorkspaceMembership, ids[0]) is None
    assert await claim_audits(factory) == []


async def test_a_disabled_admin_does_not_block_the_claim(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[1], "owner")
    async with factory() as db:
        (await db.get(Principal, ids[1])).enabled = False
        await db.commit()
    async with client(tokens[0], csrf="csrf-0") as person:
        result = await claim(person)
    assert result.status_code == 200, result.text
    async with factory() as db:
        assert (await db.get(WorkspaceMembership, ids[0])).role == "owner"


async def test_claim_refuses_a_wrong_key_and_other_credentials(managed_store):
    factory, _, tokens, ids = managed_store
    async with client(tokens[0], csrf="csrf-0") as person:
        wrong = await claim(person, key="not-the-key")
        assert wrong.status_code == 403 and wrong.json()["detail"]["code"] == "admin_key_invalid"
    # The key in the header as well as a session is two identities in one request.
    async with client(tokens[0], csrf="csrf-0", **{"X-Admin-API-Key": ADMIN_KEY}) as both:
        conflicting = await claim(both)
        assert conflicting.status_code == 401 and conflicting.json()["detail"]["code"] == "conflicting_credentials"
    # A browser write without the session's CSRF token is refused before the key is looked at.
    async with client(tokens[0]) as forged:
        assert (await forged.post("/api/auth/admin-claim", json={"admin_key": ADMIN_KEY})).status_code == 403
    # The key on its own has no person to make an owner.
    async with key_client() as key:
        alone = await claim(key)
        assert alone.status_code == 403 and alone.json()["detail"]["code"] == "signed_in_person_required"
    async with factory() as db:
        assert await db.get(WorkspaceMembership, ids[0]) is None
    assert await claim_audits(factory) == []


@pytest.mark.parametrize("key", ["ключ-администратора", ADMIN_KEY + "é", "é" * 40])
async def test_a_non_ascii_key_is_an_ordinary_mismatch(managed_store, key):
    factory, _, tokens, ids = managed_store
    async with client(tokens[0], csrf="csrf-0") as person:
        result = await claim(person, key=key)
    assert result.status_code == 403, result.text
    assert result.json()["detail"]["code"] == "admin_key_invalid"
    async with factory() as db:
        assert await db.get(WorkspaceMembership, ids[0]) is None
    assert await key_state(factory) == (None, None)


@pytest.mark.parametrize("attempt", range(3))
async def test_two_concurrent_claims_make_exactly_one_owner(managed_store, attempt):
    import asyncio
    factory, _, tokens, ids = managed_store
    async with client(tokens[0], csrf="csrf-0") as first, client(tokens[1], csrf="csrf-1") as second:
        results = await asyncio.gather(claim(first), claim(second))
    codes = sorted(result.status_code for result in results)
    assert codes == [200, 409], [result.text for result in results]
    refused = next(result for result in results if result.status_code == 409)
    assert refused.json()["detail"]["code"] == "admin_already_present"
    async with factory() as db:
        owners = (await db.scalars(select(WorkspaceMembership).where(WorkspaceMembership.role == "owner"))).all()
        assert len(owners) == 1 and owners[0].principal_id in ids
        assert (await db.get(WorkspaceAuthorityState, 1)).bootstrap_principal_id == owners[0].principal_id
    assert len(await claim_audits(factory)) == 1


async def test_a_trusted_local_browser_has_no_person_to_claim_the_workspace(managed_store, monkeypatch):
    from app.config import get_settings
    factory, *_ = managed_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    get_settings.cache_clear()
    async with client(**{"User-Agent": BROWSER}) as local:
        result = await claim(local)
    assert result.status_code == 403, result.text
    assert result.json()["detail"]["code"] == "signed_in_person_required"
    async with factory() as db:
        assert (await db.scalars(select(WorkspaceMembership))).all() == []
    assert await claim_audits(factory) == []


async def test_bootstrap_follows_the_same_no_admin_yet_rule(managed_store):
    factory, _, _, ids = managed_store
    await set_role(factory, ids[1], "operator")
    async with key_client(**{"User-Agent": "curl/8.7.1"}) as script:
        refused = await script.post("/api/auth/bootstrap", json={"principal_id": ids[0]})
        assert refused.status_code == 409 and refused.json()["detail"]["code"] == "admin_already_present"
        assert (await key_state(factory))[1] == "script"
        await set_role(factory, ids[1], "member")
        created = await script.post("/api/auth/bootstrap", json={"principal_id": ids[0]})
        assert created.status_code == 200 and created.json() == {"bootstrapped": True, "principal_id": ids[0]}
        # Repeating the same bootstrap stays a harmless no-op for scripts.
        again = await script.post("/api/auth/bootstrap", json={"principal_id": ids[0]})
        assert again.json() == {"bootstrapped": False, "already_bootstrapped": True}
        other = await script.post("/api/auth/bootstrap", json={"principal_id": ids[1]})
        assert other.status_code == 409
