"""Sensitive admin writes need a short elevation; a trusted-local browser needs a local admin code.

A signed-in admin elevates with a fresh re-authentication at the identity
provider; a trusted-local browser with a single-use code minted on the server
machine. Elevation lasts a fixed time and ends on sign-out, expiry and loss of
the admin role. The admin key is never asked.
"""

from datetime import timedelta
import json
from types import SimpleNamespace
from urllib.parse import parse_qs, unquote, urlsplit

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy import select

from app.config import get_settings
from app.http_authority import STEP_UP_ROUTES, needs_step_up
from app.main import app
from app.models.identity import CommandAudit, LocalAdminCode, Principal, WorkspaceAuthorityState, WorkspaceMembership
from app.models.user_session import UserSession
from app.services import admin_elevation, identity_service
from app.services.identity_service import digest
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


ADMIN_KEY = "managed-operator-fixture"
LOCAL_TOKEN = "l" * 43
ISSUER = "https://issuer.example"


def client(token=None, csrf=None, **headers):
    if csrf is not None:
        headers.update({"X-CSRF-Token": csrf, "Origin": "https://test"})
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             cookies={"workchord_session": token} if token else {}, headers=headers)


def key_client():
    return client(**{"X-Admin-API-Key": ADMIN_KEY})


@pytest.fixture
def clock(monkeypatch):
    """The elevation clock, moved by the test."""
    state = SimpleNamespace(now=utc_now())
    monkeypatch.setattr(admin_elevation, "utc_now", lambda: state.now)
    return state


async def set_role(factory, principal_id, role):
    async with factory() as db:
        existing = await db.get(WorkspaceMembership, principal_id)
        if existing is None:
            db.add(WorkspaceMembership(principal_id=principal_id, role=role))
        else:
            existing.role = role
        await db.commit()


async def session_of(factory, token):
    async with factory() as db:
        return await db.scalar(select(UserSession).where(UserSession.session_token_hash == digest(token)))


async def audits(factory, *actions):
    async with factory() as db:
        return (await db.scalars(select(CommandAudit).where(CommandAudit.action.in_(actions)).order_by(CommandAudit.id))).all()


def concrete(path):
    return (path.replace("{principal_id}", "999999").replace("{target_id}", "999999").replace("{actor_id}", "999999")
            .replace("{iteration_id}", "999999").replace("{filename}", "missing.json").replace("{profile_id}", "999999")
            .replace("{actor_key}", "missing-member").replace("{account_id}", "999999").replace("{window_key}", "month"))


def sensitive_writes():
    return [(method, "/api" + concrete(path)) for method, path in STEP_UP_ROUTES]


def step_up_refused(response):
    return response.status_code == 403 and response.json()["detail"]["code"] == "step_up_required"


def test_every_sensitive_write_names_a_real_route_and_matches_only_it():
    routes = {(method.upper(), path) for path, item in app.openapi()["paths"].items() for method in item}
    prefix = get_settings().api_prefix
    for method, path in STEP_UP_ROUTES:
        assert (method, prefix + path) in routes, (method, path)
        assert needs_step_up(method, concrete(path))
    assert not needs_step_up("GET", "/auth/principals/1")
    assert not needs_step_up("PUT", "/auth/principals/1/profile/extra")
    assert not needs_step_up("PUT", "/system-settings/app")
    assert not needs_step_up("POST", "/agent/actors/1/drain")
    assert not needs_step_up("POST", "/agent/team-setup/onboarding/acknowledge")
    assert not needs_step_up("POST", "/agent/team-setup/members/worker/runtime-identity/acknowledge-change/extra")
    assert not needs_step_up("PATCH", "/supplier-accounts/1")
    assert not needs_step_up("POST", "/supplier-accounts/1/observations")
    assert not needs_step_up("GET", "/supplier-accounts/1/allocations")


@pytest.fixture
def provider(managed_store, monkeypatch):
    """An OIDC provider that signs the person in again; the test sets the subject and auth_time."""
    monkeypatch.setenv("OIDC_ISSUER_URL", ISSUER)
    monkeypatch.setenv("OIDC_CLIENT_ID", "workchord-client")
    monkeypatch.setenv("OIDC_REDIRECT_URI", "https://test/api/auth/callback")
    get_settings.cache_clear()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
    jwk["kid"] = "fixture-key"
    state = SimpleNamespace(subject="subject-0", auth_time="now", nonces={}, authorizations=[])
    real_client = httpx.AsyncClient

    async def respond(request):
        if request.url.path.endswith("openid-configuration"):
            return httpx.Response(200, json={"issuer": ISSUER, "authorization_endpoint": f"{ISSUER}/authorize",
                                             "token_endpoint": f"{ISSUER}/token", "jwks_uri": f"{ISSUER}/keys"})
        if request.url.path == "/keys":
            return httpx.Response(200, json={"keys": [jwk]})
        code = parse_qs(request.content.decode())["code"][0]
        claims = {"iss": ISSUER, "sub": state.subject, "aud": "workchord-client", "nonce": state.nonces[code],
                  "iat": int(utc_now().timestamp()), "exp": int((utc_now() + timedelta(minutes=5)).timestamp())}
        if state.auth_time == "now":
            claims["auth_time"] = int(utc_now().timestamp())
        elif state.auth_time is not None:
            claims["auth_time"] = state.auth_time
        return httpx.Response(200, json={"id_token": jwt.encode(claims, key, algorithm="RS256", headers={"kid": "fixture-key"})})

    monkeypatch.setattr(identity_service, "httpx", SimpleNamespace(
        AsyncClient=lambda **kwargs: real_client(transport=httpx.MockTransport(respond), **kwargs)))
    return state


async def start_elevation(browser, provider, return_to="/settings?tab=access"):
    started = await browser.get("/api/auth/elevate", params={"return_to": return_to})
    if started.status_code != 303:
        return started, None
    authorization = parse_qs(urlsplit(started.headers["location"]).query)
    code = f"grant-{len(provider.nonces)}"
    provider.nonces[code] = authorization["nonce"][0]
    provider.authorizations.append(authorization)
    login = next(cookie for cookie in browser.cookies.jar if cookie.name == "workchord_login")
    return started, (code, authorization["state"][0], (login.value, login.domain, login.path))


async def finish_elevation(browser, attempt):
    """Complete an attempt in the browser that started it, which may have started others since."""
    code, state, (value, domain, path) = attempt
    browser.cookies.delete("workchord_login")
    browser.cookies.set("workchord_login", value, domain=domain, path=path)
    return await browser.get("/api/auth/callback", params={"code": code, "state": state})


async def elevate(browser, provider):
    started, attempt = await start_elevation(browser, provider)
    assert started.status_code == 303, started.text
    return await finish_elevation(browser, attempt)


async def test_sensitive_writes_need_a_fresh_sign_in_that_lasts_a_fixed_time(managed_store, provider, clock):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    async with client(tokens[0], csrf="csrf-0", Referer="https://test/settings?tab=access") as admin:
        for method, path in sensitive_writes():
            result = await admin.request(method, path, json={})
            assert step_up_refused(result), (method, path, result.status_code, result.text)
        refusal = (await admin.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"})).json()["detail"]
        assert unquote(refusal["elevate_url"]) == "/api/auth/elevate?return_to=/settings?tab=access"
        # Admin work that is not sensitive needs no elevation.
        assert (await admin.post("/api/auth/sessions/cleanup")).status_code == 200
        assert (await admin.get("/api/auth/me")).json()["elevated_until"] is None

        started, attempt = await start_elevation(admin, provider)
        assert started.status_code == 303, started.text
        assert provider.authorizations[-1]["prompt"] == ["login"]
        assert provider.authorizations[-1]["max_age"] == ["0"]
        finished = await finish_elevation(admin, attempt)
        assert finished.status_code == 303, finished.text
        assert finished.headers["location"] == "/settings?tab=access"
        # The elevation keeps the same session: no new session cookie is issued.
        assert "workchord_session=" not in finished.headers.get("set-cookie", "")
        stored = await session_of(factory, tokens[0])
        assert stored.elevated_until is not None
        me = (await admin.get("/api/auth/me")).json()
        assert me["elevated_until"] is not None and me["admin"] is True

        body = {"enabled": True, "reason": "Keep access on"}
        for _minute in range(3):
            assert (await admin.put(f"/api/auth/principals/{ids[1]}", json=body)).status_code == 200
            clock.now += timedelta(minutes=4)
        # Use does not extend it: fifteen minutes after the grant it has ended.
        clock.now += timedelta(minutes=3, seconds=1)
        assert step_up_refused(await admin.put(f"/api/auth/principals/{ids[1]}", json=body))
        assert (await admin.get("/api/auth/me")).json()["elevated_until"] is None
    rows = await audits(factory, admin_elevation.ELEVATION_STARTED, admin_elevation.ELEVATION_GRANTED)
    assert [(row.action, row.principal_id, row.details["method"]) for row in rows] == [
        ("admin_elevation_started", ids[0], "oidc"), ("admin_elevation_granted", ids[0], "oidc")]


async def test_a_non_admin_is_refused_as_before_not_asked_to_elevate(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "member")
    async with client(tokens[0], csrf="csrf-0") as member:
        result = await member.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"})
        assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"
        started = await member.get("/api/auth/elevate")
        assert started.status_code == 403 and started.json()["detail"]["code"] == "operator_required"


@pytest.mark.parametrize("case", ["no_auth_time", "other_person", "stale_sign_in"])
async def test_a_failed_re_authentication_does_not_elevate_and_is_recorded(managed_store, provider, case):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    await set_role(factory, ids[1], "owner")
    if case == "no_auth_time":
        provider.auth_time, expected = None, "step_up_unsupported_provider"
    elif case == "other_person":
        provider.subject, expected = "subject-1", "step_up_identity_mismatch"
    else:
        provider.auth_time, expected = int((utc_now() - timedelta(hours=1)).timestamp()), "step_up_not_fresh"
    async with client(tokens[0], csrf="csrf-0") as owner:
        result = await elevate(owner, provider)
        assert result.status_code == 403, result.text
        assert result.json()["detail"]["code"] == expected
        assert step_up_refused(await owner.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"}))
    assert (await session_of(factory, tokens[0])).elevated_until is None
    assert (await session_of(factory, tokens[1])).elevated_until is None
    refused = await audits(factory, admin_elevation.ELEVATION_REFUSED)
    assert [(row.principal_id, row.details["reason"], row.details["method"]) for row in refused] == [(ids[0], expected, "oidc")]
    # No token or claim is recorded.
    assert set(refused[0].details) == {"method", "session_id", "reason"}


async def test_repeated_failures_are_rate_limited_until_the_window_passes(managed_store, provider, clock):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    provider.auth_time = None
    async with client(tokens[0], csrf="csrf-0") as admin:
        pending = []
        for _attempt in range(6):
            started, attempt = await start_elevation(admin, provider)
            assert started.status_code == 303
            pending.append(attempt)
        for attempt in pending[:5]:
            assert (await finish_elevation(admin, attempt)).json()["detail"]["code"] == "step_up_unsupported_provider"
        # Five failures: a new start and a pending completion are both refused, even with a good provider.
        provider.auth_time = "now"
        limited = await admin.get("/api/auth/elevate")
        assert limited.status_code == 429 and limited.json()["detail"]["code"] == "elevation_rate_limited"
        limited = await finish_elevation(admin, pending[5])
        assert limited.status_code == 429 and limited.json()["detail"]["code"] == "elevation_rate_limited"
        assert (await session_of(factory, tokens[0])).elevated_until is None
        clock.now += timedelta(minutes=15, seconds=1)
        assert (await elevate(admin, provider)).status_code == 303
    reasons = [row.details["reason"] for row in await audits(factory, admin_elevation.ELEVATION_REFUSED)]
    assert reasons == ["step_up_unsupported_provider"] * 5 + ["elevation_rate_limited"] * 2


async def test_elevation_ends_on_sign_out(managed_store, provider):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    async with client(tokens[0], csrf="csrf-0") as admin:
        assert (await elevate(admin, provider)).status_code == 303
        assert (await admin.post("/api/auth/logout")).status_code == 200
    stored = await session_of(factory, tokens[0])
    assert stored.revoked_at is not None and stored.elevated_until is None


async def test_elevation_ends_when_the_admin_role_is_revoked(managed_store, provider):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    await set_role(factory, ids[1], "operator")
    async with client(tokens[0], csrf="csrf-0") as owner, client(tokens[1], csrf="csrf-1") as operator:
        provider.subject = "subject-1"
        assert (await elevate(operator, provider)).status_code == 303
        body = {"enabled": True, "reason": "Keep access on"}
        assert (await operator.put(f"/api/auth/principals/{ids[0]}", json=body)).status_code == 200
        provider.subject = "subject-0"
        assert (await elevate(owner, provider)).status_code == 303
        revoked = await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Admin no longer needed"})
        assert revoked.status_code == 200, revoked.text
        result = await operator.put(f"/api/auth/principals/{ids[0]}", json=body)
        assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"
        assert (await session_of(factory, tokens[1])).elevated_until is None
        # Granting the role again does not bring the old elevation back.
        regranted = await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "operator", "reason": "Admin needed again"})
        assert regranted.status_code == 200, regranted.text
        assert step_up_refused(await operator.put(f"/api/auth/principals/{ids[0]}", json=body))


async def test_the_admin_key_is_never_asked_to_elevate(managed_store):
    _, _, _, ids = managed_store
    async with key_client() as key:
        for method, path in sensitive_writes():
            result = await key.request(method, path, json={})
            assert not step_up_refused(result), (method, path, result.text)
            assert result.status_code not in {401, 403}, (method, path, result.status_code, result.text)
        assert (await key.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"})).status_code == 200


async def test_switching_step_up_off_leaves_admin_only(managed_store, monkeypatch):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    monkeypatch.setenv("WORKCHORD_ADMIN_STEP_UP_ENABLED", "false")
    get_settings.cache_clear()
    async with client(tokens[0], csrf="csrf-0") as admin:
        assert (await admin.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"})).status_code == 200
    await set_role(factory, ids[0], "member")
    async with client(tokens[0], csrf="csrf-0") as member:
        result = await member.put(f"/api/auth/principals/{ids[1]}", json={"enabled": True, "reason": "Keep access on"})
        assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"


def test_the_step_up_lifetime_is_bounded(monkeypatch):
    from app.config import Settings
    for value in ("59", "3601"):
        monkeypatch.setenv("AUTH_STEP_UP_SECONDS", value)
        with pytest.raises(ValueError):
            Settings()
    monkeypatch.setenv("AUTH_STEP_UP_SECONDS", "60")
    assert Settings().auth_step_up_seconds == 60


@pytest.fixture
async def local_store(delivery_store, monkeypatch):
    """A trusted-local workspace with one browser session and the admin key configured."""
    factory, scenario, _ = delivery_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    monkeypatch.setenv("CORS_ORIGINS", '["https://test"]')
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN_KEY)
    get_settings.cache_clear()
    from app.models.team_member import TeamMemberProfile
    async with factory() as db:
        system = Principal(kind="system", display_name="Operator API")
        db.add(system)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=system.id))
        db.add(UserSession(session_token_hash=digest(LOCAL_TOKEN), ip_address="192.0.2.1", user_agent="local-browser",
                           expires_at=utc_now() + timedelta(hours=1)))
        profile = await db.scalar(select(TeamMemberProfile).where(TeamMemberProfile.seed_key.is_(None)).limit(1))
        await db.commit()
        ids = SimpleNamespace(system=system.id, profile=profile.id if profile else 999999)
    try:
        yield factory, scenario, ids
    finally:
        get_settings.cache_clear()


async def mint(factory):
    from app.cli.local_admin_code import issue
    code, _expires = await issue(factory)
    return code


async def test_a_trusted_local_browser_is_not_admin_before_a_local_code(local_store, clock):
    factory, _, ids = local_store
    principal_write = (f"/api/auth/principals/{ids.system}", {"enabled": True, "reason": "Keep the key identity on"})
    async with client(LOCAL_TOKEN) as browser:
        me = (await browser.get("/api/auth/me")).json()
        assert me["admin"] is False and me["local_admin_confirmed"] is False and me["csrf_token"] is None
        assert (await browser.get("/api/auth/principals")).json()["detail"]["code"] == "operator_required"
        assert (await browser.post("/api/auth/sessions/cleanup")).json()["detail"]["code"] == "operator_required"
        for method, path in sensitive_writes():
            result = await browser.request(method, path, json={})
            assert step_up_refused(result), (method, path, result.status_code, result.text)
            assert result.json()["detail"]["local_confirm_url"] == "/api/auth/local-admin/confirm"
        assert step_up_refused(await browser.put(principal_write[0], json=principal_write[1]))
        # Elevation through the identity provider is not how a local browser confirms.
        assert (await browser.get("/api/auth/elevate")).json()["detail"]["code"] == "local_admin_code_required"

        code = await mint(factory)
        assert len(code) == 8
        confirmed = await browser.post("/api/auth/local-admin/confirm", json={"code": code})
        assert confirmed.status_code == 200, confirmed.text
        csrf = confirmed.json()["csrf_token"]
        assert csrf and confirmed.json()["local_admin_confirmed"] is True
        me = (await browser.get("/api/auth/me")).json()
        assert me["admin"] is True and me["local_admin_confirmed"] is True and me["csrf_token"] == csrf
        assert me["elevated_until"] is not None
        assert (await browser.get("/api/auth/principals")).status_code == 200

        # An admin write must carry the session's CSRF token (and come from an allowed origin).
        # The refusal keeps its code and names the cause; a disallowed origin is echoed, the token never.
        for headers, reason in (({}, "csrf_missing"), ({"X-CSRF-Token": "wrong"}, "csrf_missing"),
                                ({"X-CSRF-Token": csrf, "Origin": "https://attacker.example"}, "origin_not_allowed"),
                                ({"Origin": "https://attacker.example"}, "origin_not_allowed")):
            for result in (await browser.post("/api/auth/sessions/cleanup", headers=headers),
                           await browser.put(principal_write[0], json=principal_write[1], headers=headers)):
                detail = result.json()["detail"]
                assert result.status_code == 403 and detail["code"] == "request_integrity_required", headers
                assert detail["reason"] == reason, (headers, detail)
                assert csrf not in result.text
                if reason == "origin_not_allowed":
                    assert detail["origin"] == "https://attacker.example"
                    assert "https://attacker.example" in detail["message"] and "CORS_ORIGINS" in detail["message"]
                else:
                    assert "origin" not in detail
        signed = {"X-CSRF-Token": csrf, "Origin": "https://test"}
        assert (await browser.post("/api/auth/sessions/cleanup", headers=signed)).status_code == 200
        assert (await browser.put(principal_write[0], json=principal_write[1], headers=signed)).status_code == 200
        # The server's own origin is allowed as well.
        assert (await browser.post("/api/auth/sessions/cleanup", headers={"X-CSRF-Token": csrf, "Origin": "http://test"})).status_code == 200

        # After the lifetime the session stays admin but sensitive writes need a new code.
        clock.now += timedelta(seconds=get_settings().auth_step_up_seconds + 1)
        assert (await browser.post("/api/auth/sessions/cleanup", headers=signed)).status_code == 200
        assert step_up_refused(await browser.put(principal_write[0], json=principal_write[1], headers=signed))
        # A used code does not work twice.
        reused = await browser.post("/api/auth/local-admin/confirm", json={"code": code})
        assert reused.status_code == 403 and reused.json()["detail"]["code"] == "local_admin_code_invalid"
        again = await browser.post("/api/auth/local-admin/confirm", json={"code": (await mint(factory)).lower()})
        assert again.status_code == 200, again.text
        assert again.json()["csrf_token"] == csrf
        assert (await browser.put(principal_write[0], json=principal_write[1], headers=signed)).status_code == 200

        # Sign-out ends confirmation and elevation with the session.
        assert (await browser.post("/api/auth/logout", headers=signed)).status_code == 200
    stored = await session_of(factory, LOCAL_TOKEN)
    assert stored.revoked_at is not None and stored.elevated_until is None
    rows = await audits(factory, admin_elevation.ELEVATION_STARTED, admin_elevation.ELEVATION_GRANTED, admin_elevation.ELEVATION_REFUSED)
    assert [(row.action, row.principal_id, row.details["method"]) for row in rows] == [
        ("admin_elevation_started", ids.system, "local_code"),
        ("admin_elevation_granted", None, "local_code"),
        ("admin_elevation_refused", None, "local_code"),
        ("admin_elevation_started", ids.system, "local_code"),
        ("admin_elevation_granted", None, "local_code"),
    ]
    async with factory() as db:
        # Minting the second code removed the used first one; only hashes are stored.
        codes = (await db.scalars(select(LocalAdminCode))).all()
        assert len(codes) == 1 and codes[0].used_at is not None
        assert code not in {row.code_hash for row in codes}


async def test_minting_a_code_removes_used_and_expired_codes(local_store, clock):
    factory, _, _ = local_store
    async with client(LOCAL_TOKEN) as browser:
        used = await mint(factory)
        assert (await browser.post("/api/auth/local-admin/confirm", json={"code": used})).status_code == 200
        await mint(factory)  # expires unused
        clock.now += timedelta(minutes=5, seconds=1)
        pending = await mint(factory)
    async with factory() as db:
        codes = (await db.scalars(select(LocalAdminCode))).all()
        assert [row.code_hash for row in codes] == [admin_elevation.code_digest(pending)]


async def test_wrong_codes_from_many_sessions_hit_a_workspace_limit(local_store, clock, monkeypatch):
    factory, _, _ = local_store
    monkeypatch.setattr(admin_elevation, "LOCAL_WORKSPACE_FAILURE_LIMIT", 3)
    for _session in range(3):
        async with client() as browser:
            result = await browser.post("/api/auth/local-admin/confirm", json={"code": "WRONGCOD"})
            assert result.json()["detail"]["code"] == "local_admin_code_invalid"
    good = await mint(factory)
    for _session in range(4):
        async with client() as browser:
            limited = await browser.post("/api/auth/local-admin/confirm", json={"code": good})
            assert limited.status_code == 429 and limited.json()["detail"]["code"] == "elevation_rate_limited"
    # The workspace limit is recorded once in the window, however many sessions try.
    refused = await audits(factory, admin_elevation.ELEVATION_REFUSED)
    assert [row.details["reason"] for row in refused] == ["local_admin_code_invalid"] * 3 + ["elevation_rate_limited"]
    clock.now += timedelta(minutes=15, seconds=1)
    fresh = await mint(factory)
    async with client() as browser:
        assert (await browser.post("/api/auth/local-admin/confirm", json={"code": fresh})).status_code == 200


NON_ASCII = "csrf-é".encode("latin-1")


async def test_a_non_ascii_csrf_token_or_key_is_an_ordinary_refusal(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    async with client(tokens[0], **{"X-CSRF-Token": NON_ASCII, "Origin": "https://test"}) as admin:
        result = await admin.post("/api/auth/sessions/cleanup")
        assert result.status_code == 403 and result.json()["detail"]["code"] == "request_integrity_required"
        assert result.json()["detail"]["reason"] == "csrf_missing"
    async with client(**{"X-Admin-API-Key": NON_ASCII}) as key:
        assert (await key.get("/api/auth/principals")).status_code == 401


async def test_a_non_ascii_csrf_token_from_a_local_admin_is_an_ordinary_refusal(local_store):
    factory, _, _ = local_store
    async with client(LOCAL_TOKEN) as browser:
        assert (await browser.post("/api/auth/local-admin/confirm", json={"code": await mint(factory)})).status_code == 200
        result = await browser.post("/api/auth/sessions/cleanup", headers={"X-CSRF-Token": NON_ASCII})
        assert result.status_code == 403 and result.json()["detail"]["code"] == "request_integrity_required"
        assert result.json()["detail"]["reason"] == "csrf_missing"


async def test_a_local_code_expires_and_wrong_codes_are_rate_limited(local_store, clock):
    factory, _, _ = local_store
    async with client(LOCAL_TOKEN) as browser:
        expired = await mint(factory)
        clock.now += timedelta(minutes=5, seconds=1)
        result = await browser.post("/api/auth/local-admin/confirm", json={"code": expired})
        assert result.status_code == 403 and result.json()["detail"]["code"] == "local_admin_code_invalid"
        for _attempt in range(4):
            result = await browser.post("/api/auth/local-admin/confirm", json={"code": "WRONGCOD"})
            assert result.json()["detail"]["code"] == "local_admin_code_invalid"
        good = await mint(factory)
        limited = await browser.post("/api/auth/local-admin/confirm", json={"code": good})
        assert limited.status_code == 429 and limited.json()["detail"]["code"] == "elevation_rate_limited"
        assert (await browser.get("/api/auth/me")).json()["admin"] is False
        # Another browser session is limited on its own.
        async with client() as other:
            other_good = await mint(factory)
            assert (await other.post("/api/auth/local-admin/confirm", json={"code": other_good})).status_code == 200
        clock.now += timedelta(minutes=15, seconds=1)
        fresh = await mint(factory)
        assert (await browser.post("/api/auth/local-admin/confirm", json={"code": fresh})).status_code == 200
    refused = await audits(factory, admin_elevation.ELEVATION_REFUSED)
    assert [row.details["reason"] for row in refused] == ["local_admin_code_invalid"] * 5 + ["elevation_rate_limited"]


async def test_the_admin_key_works_unchanged_in_a_trusted_local_workspace(local_store):
    factory, _, ids = local_store
    async with key_client() as key:
        for method, path in sensitive_writes():
            result = await key.request(method, path, json={})
            assert result.status_code not in {401, 403}, (method, path, result.status_code, result.text)
        assert (await key.put(f"/api/auth/principals/{ids.system}", json={"enabled": True, "reason": "Keep the key identity on"})).status_code == 200
        # No HTTP route mints a code, and the key cannot confirm a browser.
        result = await key.post("/api/auth/local-admin/confirm", json={"code": "ABCDEFGH"})
        assert result.status_code == 409 and result.json()["detail"]["code"] == "local_admin_unavailable"
    async with factory() as db:
        assert (await db.scalars(select(LocalAdminCode))).all() == []


async def test_the_code_command_refuses_a_managed_workspace(monkeypatch, capsys):
    from app.cli import local_admin_code
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    get_settings.cache_clear()
    try:
        assert await local_admin_code._run() == 2
    finally:
        get_settings.cache_clear()
    assert "trusted_local" in capsys.readouterr().err
