"""An agent's read-only admin browser session: issued for admin:read only, reads, never writes, never renewed."""

from datetime import timedelta
import json
import re

import httpx
import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.admin_read import ADMIN_READ_SCOPE
from app.authority import AuthorityError
from app.config import Settings, get_settings
from app.main import app
from app.models.identity import CommandAudit, Principal
from app.models.user_session import UserSession
from app.services.identity_service import IdentityService, digest
from app.utils.time import as_utc, utc_now
from tests.test_agent_admin_read import api_routes
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


ADMIN_KEY = "managed-operator-fixture"
SESSION_PATH = "/api/auth/agent-admin-session"


def client(cookie=None, **headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             cookies={"workchord_session": cookie} if cookie else {}, headers=headers)


async def create_agent(name, scopes):
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as key:
        created = await key.post("/api/agent/actors", json={"name": name, "display_name": name.title(), "scopes": scopes})
        assert created.status_code == 201, created.text
        return created.json()["id"], created.json()["api_key"]


async def open_session(api_key):
    async with client(**{"X-Agent-API-Key": api_key}) as agent:
        response = await agent.post(SESSION_PATH)
    assert response.status_code == 201, response.text
    return response, response.cookies["workchord_session"]


async def csrf_of(factory, token):
    async with factory() as db:
        return (await db.scalars(select(UserSession).where(UserSession.session_token_hash == digest(token)))).one().csrf_token


async def test_an_agent_with_the_scope_obtains_the_session_and_without_it_is_refused(managed_store):
    _, _, human_tokens, _ = managed_store
    _, reader_key = await create_agent("session-reader", [ADMIN_READ_SCOPE, "planning:read"])
    _, planner_key = await create_agent("session-planner", ["planning:read"])

    response, _ = await open_session(reader_key)
    body = response.json()
    assert body["access"] == "observe" and body["renewable"] is False and body["lifetime_seconds"] == 1800
    assert "token" not in json.dumps(body)
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "max-age=1800" in cookie and "path=/api" in cookie and "samesite=lax" in cookie

    async with client(**{"X-Agent-API-Key": planner_key}) as planner:
        refused = await planner.post(SESSION_PATH)
    assert refused.status_code == 403 and refused.json()["detail"]["code"] == "agent_scope_required"
    assert "admin:read" in refused.json()["detail"]["message"]
    async with client() as anonymous:
        assert (await anonymous.post(SESSION_PATH)).status_code == 401
    # The static key is not an agent, and a person's session is not an agent key.
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as key:
        assert (await key.post(SESSION_PATH)).json()["detail"]["code"] == "agent_scope_required"
    async with client(human_tokens[0], **{"X-CSRF-Token": "csrf-0"}) as person:
        assert (await person.post(SESSION_PATH)).status_code == 403


async def test_the_session_reads_admin_screens_redacted_and_audited(managed_store):
    factory, _, _, _ = managed_store
    reader_id, reader_key = await create_agent("screen-reader", [ADMIN_READ_SCOPE, "planning:read"])
    _, token = await open_session(reader_key)
    async with client(token) as browser:
        me = (await browser.get("/api/auth/me")).json()
        settings = await browser.get("/api/system-settings")
        actors = await browser.get("/api/agent/actors")
        projects = await browser.get("/api/projects")
    assert me["authenticated"] is True and me["principal"]["kind"] == "agent"
    assert me["access"] == "observe" and me["admin"] is False
    assert me["agent_admin_session"]["actor_id"] == reader_id and me["agent_admin_session"]["renewable"] is False
    assert me["observer"]["renewable_until"] == me["observer"]["expires_at"] == me["agent_admin_session"]["expires_at"]
    assert settings.status_code == 200, settings.text
    assert actors.status_code == 200, actors.text
    assert projects.status_code == 200, projects.text
    assert "api_key" not in actors.text and "pmag_" not in actors.text

    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == reader_id))
        session = (await db.scalars(select(UserSession).where(UserSession.session_token_hash == digest(token)))).one()
        created = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "agent_admin_session_created"))).one()
        reads = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "admin_read").order_by(CommandAudit.id))).all()
    assert session.principal_id == principal.id and session.access == "observe"
    assert created.principal_id == principal.id
    assert created.details["actor_id"] == reader_id and created.details["session"] == session.public_id
    assert created.details["lifetime_seconds"] == 1800
    assert token not in json.dumps(created.details) and session.csrf_token not in json.dumps(created.details)
    assert [(row.principal_id, row.details["route"], row.details["session_id"]) for row in reads] == [
        (principal.id, "/system-settings", session.id), (principal.id, "/agent/actors", session.id)]


@pytest.mark.parametrize("mode", ["managed", "trusted_local"])
async def test_every_request_but_a_read_and_sign_out_is_refused_on_the_session(managed_store, monkeypatch, mode):
    """Every route of the app with a method other than GET and HEAD refuses the session before it decides.

    The refusal is the same read_only_credential everywhere, public capabilities
    and the identity routes that need no credential included, and whether the
    session travels as the cookie or as a bearer token. Only its own sign-out
    goes through, last.
    """
    factory, scenario, _, _ = managed_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", mode)
    get_settings.cache_clear()
    reader_id, reader_key = await create_agent("write-walker", [ADMIN_READ_SCOPE, "planning:read", "admin"])
    _, token = await open_session(reader_key)
    csrf = await csrf_of(factory, token)
    async with factory() as db:
        audit_before = await db.scalar(select(CommandAudit.id).order_by(CommandAudit.id.desc()).limit(1))
    ids = {"task_id": next(iter(scenario.tasks.values())), "iteration_id": scenario.iterations[0],
           "project_id": scenario.projects[0], "actor_id": reader_id}
    headers = {"X-CSRF-Token": csrf, "Origin": "https://test"}
    refused, logout = 0, None
    async with client(token, **headers) as cookie, client(**headers, Authorization=f"Bearer {token}") as bearer:
        for template, route in api_routes():
            for method in sorted(route.methods - {"GET", "HEAD"}):
                path = re.sub(r"\{(\w+)\}", lambda match: str(ids.get(match.group(1), 1)), template)
                if (method, path) == ("POST", "/api/auth/logout"):
                    logout = path
                    continue
                for browser in (cookie, bearer):
                    result = await browser.request(method, path, json={})
                    case = (method, template, result.status_code, result.text[:300])
                    assert result.status_code == 403, case
                    assert result.json()["detail"]["code"] == "read_only_credential", case
                    refused += 1
        assert refused > 200
        assert logout is not None
        signed_out = await cookie.post(logout)
        assert signed_out.status_code == 200, signed_out.text
    async with factory() as db:
        session = (await db.scalars(select(UserSession).where(UserSession.session_token_hash == digest(token)))).one()
        written = (await db.scalars(select(CommandAudit).where(CommandAudit.id > (audit_before or 0)))).all()
    assert session.revoked_at is not None
    # Nothing was recorded but reads; the walk changed nothing.
    assert {row.action for row in written} <= {"admin_read"}


async def test_the_session_cannot_be_renewed_or_combined_with_another_credential(managed_store):
    factory, _, _, _ = managed_store
    _, reader_key = await create_agent("no-renewal", [ADMIN_READ_SCOPE])
    _, token = await open_session(reader_key)
    csrf = await csrf_of(factory, token)
    async with client(token, **{"X-CSRF-Token": csrf}) as browser:
        assert (await browser.post("/api/auth/native-token")).json()["detail"]["code"] == "read_only_credential"
        assert (await browser.post("/api/session/rotate")).json()["detail"]["code"] == "read_only_credential"
        for extra in ({"X-Admin-API-Key": ADMIN_KEY}, {"X-Agent-API-Key": reader_key}):
            mixed = await browser.get("/api/system-settings", headers=extra)
            assert mixed.status_code == 401 and mixed.json()["detail"]["code"] == "conflicting_credentials", mixed.text
    async with factory() as db:
        session = (await db.scalars(select(UserSession).where(UserSession.session_token_hash == digest(token)))).one()
        session_id, principal_id = session.id, session.principal_id
        with pytest.raises(AuthorityError) as refused:
            await IdentityService(db).renew_session(session_id, "192.0.2.1", "test", rotate=False)
    assert refused.value.code == "session_renewal_unavailable"
    async with factory() as db:
        assert (await db.scalars(select(UserSession.id).where(UserSession.principal_id == principal_id))).all() == [session_id]


async def test_the_session_expires_at_the_configured_lifetime(managed_store, monkeypatch):
    factory, _, _, _ = managed_store
    monkeypatch.setenv("AUTH_AGENT_ADMIN_SESSION_SECONDS", "120")
    get_settings.cache_clear()
    _, reader_key = await create_agent("short-session", [ADMIN_READ_SCOPE])
    before = utc_now()
    response, token = await open_session(reader_key)
    assert response.json()["lifetime_seconds"] == 120
    async with factory() as db:
        session = (await db.scalars(select(UserSession).where(UserSession.session_token_hash == digest(token)))).one()
        assert before + timedelta(seconds=119) <= as_utc(session.expires_at) <= utc_now() + timedelta(seconds=120)
        session.expires_at = utc_now() - timedelta(seconds=1)
        await db.commit()
    async with client(token) as browser:
        assert (await browser.get("/api/auth/me")).json()["authentication_error"] == "session_expired"
        expired = await browser.get("/api/system-settings")
    assert expired.status_code == 401 and expired.json()["detail"]["code"] == "session_expired"


async def test_revoking_the_scope_ends_the_session_on_its_next_request(managed_store):
    reader_id, reader_key = await create_agent("revoked-reader", [ADMIN_READ_SCOPE, "planning:read"])
    _, token = await open_session(reader_key)
    async with client(token) as browser, client(**{"X-Admin-API-Key": ADMIN_KEY}) as key:
        assert (await browser.get("/api/system-settings")).status_code == 200
        revoked = await key.patch(f"/api/agent/actors/{reader_id}", json={"scopes": ["planning:read"]})
        assert revoked.status_code == 200, revoked.text
        ended = await browser.get("/api/projects")
    assert ended.status_code == 401 and ended.json()["detail"]["code"] == "session_revoked"


async def test_the_full_admin_scope_is_not_carried_into_the_session(managed_store):
    _, admin_key = await create_agent("full-admin-browser", ["admin", ADMIN_READ_SCOPE])
    _, token = await open_session(admin_key)
    async with client(token) as browser:
        status = await browser.get("/api/agent/team-setup/status")
        me = (await browser.get("/api/auth/me")).json()
        export = await browser.get("/api/iterations/1/export")
    assert status.status_code == 200, status.text
    assert status.json()["can_mutate"] is False
    assert me["admin"] is False
    # An admin route outside the admin reads stays closed to the session.
    assert export.status_code == 403, export.text


def test_the_lifetime_is_short_by_construction():
    assert Settings().auth_agent_admin_session_seconds == 1800
    for value in (59, 1801, 24 * 60 * 60):
        with pytest.raises(ValidationError):
            Settings(auth_agent_admin_session_seconds=value)
