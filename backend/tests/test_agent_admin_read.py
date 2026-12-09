"""The admin:read agent scope: listed admin reads with an agent's own key, redacted, audited, never writes."""

import json
import re

import httpx
import pytest
from sqlalchemy import select
from starlette.requests import Request

from app.admin_read import ADMIN_READ_ROUTES, ADMIN_READ_SCOPE, admin_read_route, redact_admin_read, secret_field_name
from app.authority import Authority
from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentRunEvent
from app.models.identity import CommandAudit, Principal
from app.models.outbound_webhook import OutboundWebhookTarget
from app.schemas.agent import SUPPORTED_AGENT_SCOPES
from app.services.agent_team_setup_service import extra_scopes_held, preset_scopes_missing
from tests.support.routes import api_routes
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import client as session_client, managed_store  # noqa: F401  (fixture)
from tests.test_observer_sessions import local_store  # noqa: F401  (fixture)


ADMIN_KEY = "managed-operator-fixture"
# Values seeded where an admin reader could meet them; none may come back.
SEEDED_SECRETS = {
    "llm": "sk-seededLlmProviderKey0123456789",
    "github": "ghp_SeededGithubToken0123456789abcd",
    "smtp": "seeded-smtp-password-value",
    "webhook_secret": "seeded-webhook-signing-secret",
    "webhook_header": "Bearer seeded-webhook-header-token",
    "trace_key": "pmag_seededAgentKeyInATrace0123456789",
    "trace_password": "seeded-trace-password-value",
}


def client(**headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test", headers=headers)


def key_client():
    return client(**{"X-Admin-API-Key": ADMIN_KEY})


def agent_client(api_key):
    return client(**{"X-Agent-API-Key": api_key})


async def create_agent(name, scopes):
    async with key_client() as key:
        created = await key.post("/api/agent/actors", json={"name": name, "display_name": name.title(), "scopes": scopes})
        assert created.status_code == 201, created.text
        return created.json()["id"], created.json()["api_key"]


def concrete(template, ids):
    return "/api" + re.sub(r"\{(\w+)\}", lambda match: str(ids.get(match.group(1), 999999)), template)


async def seed_reads(factory, scenario, actor_id):
    """Seed one row behind each detail route and credential material behind several reads."""
    async with factory() as db:
        db.add(OutboundWebhookTarget(name="Ops", url="https://hooks.example.com/private-path", secret=SEEDED_SECRETS["webhook_secret"],
                                     headers_json={"Authorization": SEEDED_SECRETS["webhook_header"]},
                                     subscribed_events_json=["task.created"], enabled=True))
        run = AgentRun(actor_id=actor_id, status="completed",
                       run_metadata=json.dumps({"api_key": SEEDED_SECRETS["trace_key"], "password": SEEDED_SECRETS["trace_password"]}))
        db.add(run)
        await db.flush()
        db.add(AgentRunEvent(run_id=run.id, event_type="agent.log", message=f"Connected with {SEEDED_SECRETS['trace_key']}",
                             payload=json.dumps({"credential_ref": "sink/secret-path", "token": SEEDED_SECRETS["trace_key"]})))
        await db.commit()
        return {"run_id": run.id, "iteration_id": scenario.iterations[0]}


@pytest.fixture
def seeded_secret_settings(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", SEEDED_SECRETS["llm"])
    monkeypatch.setenv("GITHUB_TOKEN", SEEDED_SECRETS["github"])
    monkeypatch.setenv("SMTP_PASSWORD", SEEDED_SECRETS["smtp"])
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_the_scope_is_supported_and_no_preset_holds_it():
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    assert ADMIN_READ_SCOPE in SUPPORTED_AGENT_SCOPES
    assert all(ADMIN_READ_SCOPE not in scopes for scopes in ROLE_SCOPE_PRESETS.values())


def test_every_listed_admin_read_is_a_real_get_route():
    prefix = get_settings().api_prefix
    gets = {path[len(prefix):] for path, route in api_routes() if "GET" in route.methods and path.startswith(prefix + "/")}
    assert ADMIN_READ_ROUTES <= gets, sorted(ADMIN_READ_ROUTES - gets)


def test_no_route_with_another_method_is_marked_an_admin_read():
    """Every route and method of the app, walked: only GET on a listed route qualifies."""
    reader = Authority(1, "agent", actor_id=1, scopes=frozenset({ADMIN_READ_SCOPE}))
    full_admin = Authority(1, "agent", actor_id=1, scopes=frozenset({ADMIN_READ_SCOPE, "admin"}))
    checked, marked_gets = 0, set()
    for path, route in api_routes():
        for method in route.methods:
            request = Request({"type": "http", "method": method, "path": path, "route": route, "headers": [], "query_string": b""})
            marked = admin_read_route(reader, request)
            assert admin_read_route(full_admin, request) is None
            if method == "GET":
                if marked is not None:
                    marked_gets.add(marked)
            else:
                assert marked is None, (method, path)
                checked += 1
    assert checked > 100
    assert marked_gets == ADMIN_READ_ROUTES


async def test_an_agent_with_the_scope_reads_every_listed_route_and_without_it_is_refused(managed_store, seeded_secret_settings):
    factory, scenario, _, _ = managed_store
    reader_id, reader_key = await create_agent("admin-reader", [ADMIN_READ_SCOPE])
    _, plain_key = await create_agent("plain-agent", [])
    _, planner_key = await create_agent("planning-agent", ["planning:read"])
    ids = await seed_reads(factory, scenario, reader_id)
    # Rows the admin key already reads stand behind the detail routes.
    async with key_client() as key:
        catalog = (await key.get("/api/agent/model-catalog")).json()
        bindings = (await key.get("/api/agent/model-bindings")).json()
        if catalog:
            ids["catalog_key"] = catalog[0]["key"]
        if bindings:
            ids["binding_id"] = bindings[0]["id"]
    # Reads a scoped agent key could not make before this scope existed.
    admin_only = {"/auth/principals", "/auth/admin-key-usage", "/system-settings", "/email-settings", "/scheduling-rules", "/outbound-webhooks/targets",
                  "/outbound-webhooks/deliveries", "/github/status-automation-rules", "/maintenance-windows",
                  "/maintenance-windows/{window_id}", "/agent/team-setup/starting-points",
                  "/agent/team-setup/report", "/iterations/{iteration_id}/hierarchy-audit", "/tasks/migration-diagnostics"}
    assert admin_only <= ADMIN_READ_ROUTES
    bodies, read = [], set()
    async with (agent_client(reader_key) as reader, agent_client(plain_key) as plain, agent_client(planner_key) as planner,
                key_client() as key):
        for template in sorted(ADMIN_READ_ROUTES):
            path = concrete(template, ids)
            result = await reader.get(path)
            # The reader gets what the admin key gets: a missing row is 404 and an
            # unconfigured role-package catalog is 409 for both.
            expected = await key.get(path)
            assert result.status_code == expected.status_code, (template, result.status_code, result.text)
            assert result.status_code not in {401, 403}, template
            if result.status_code == 200:
                read.add(template)
            bodies.append(result.text)
            assert (await plain.get(path)).status_code in {401, 403}, template
            if template in admin_only:
                refused = await planner.get(path)
                assert refused.status_code in {401, 403}, (template, refused.status_code, refused.text)
        status = (await reader.get("/api/agent/team-setup/status")).json()
        assert status["can_mutate"] is False
        # The scope reaches nothing beyond the listed reads.
        assert (await reader.get("/api/projects")).status_code == 403
        assert (await reader.get("/api/agent/team-setup/topology")).status_code in {401, 403}
        # The admin key still sees the seeded trace; only the admin reader's copy is redacted.
        assert SEEDED_SECRETS["trace_key"] in (await key.get(f"/api/agent/runs/{ids['run_id']}")).text
    assert len(read) >= 18, sorted(ADMIN_READ_ROUTES - read)
    text = "\n".join(bodies)
    for name, value in SEEDED_SECRETS.items():
        assert value not in text, name
    assert "sink/secret-path" not in text
    assert "[redacted]" in text


def same_agent(body):
    """A refusal as any agent without a project role gets it: the notice names each agent's own principal."""
    notice = body.get("access_notice") if isinstance(body, dict) else None
    return {**body, "access_notice": {**notice, "principal_id": None}} if notice else body


async def test_the_scope_never_satisfies_a_write(managed_store):
    """Every route of the app with a method other than GET refuses an agent that holds only admin:read.

    The refusal is 401 or 403 wherever the server decides authority before it
    reads the request (or 404 resource_unavailable, where the authority check
    hides a task outside the credential's projects). Agent protocol routes
    under /api/agent/ check the scope their service needs before the body, so
    they refuse here with 403 too. Two kinds of route decide later, and for them
    the reader must get exactly what an agent with no scopes at all gets, so the
    scope adds nothing:

    - public capabilities (native connection pairing, web intake, the GitHub
      webhook) need no credential and refuse a malformed request with 400/422;
    - the few agent routes no scope governs (AGENT_WRITE_ROUTES_WITHOUT_SCOPE)
      refuse an empty body with 422 (and a missing path row with 404).
    """
    from app.http_authority import AGENT_ADMIN_SESSION_ROUTE, public_capability
    from tests.test_agent_write_route_authority import AGENT_WRITE_ROUTES_WITHOUT_SCOPE

    factory, scenario, _, _ = managed_store
    reader_id, reader_key = await create_agent("write-probe", [ADMIN_READ_SCOPE])
    _, scopeless_key = await create_agent("scopeless-probe", [])
    async with factory() as db:
        before = await db.scalar(select(AgentActor.scopes).where(AgentActor.id == reader_id))
    ids = {"task_id": next(iter(scenario.tasks.values())), "iteration_id": scenario.iterations[0], "project_id": scenario.projects[0]}
    prefix = get_settings().api_prefix
    attempted, authority_refusals, deferred = 0, 0, []
    async with agent_client(reader_key) as reader, agent_client(scopeless_key) as scopeless:
        for template, route in api_routes():
            for method in sorted(route.methods - {"GET", "HEAD"}):
                if (method, template) == ("POST", prefix + AGENT_ADMIN_SESSION_ROUTE):
                    # The scope's own exchange for a read-only browser session, which
                    # changes nothing either (test_agent_admin_session).
                    continue
                path = re.sub(r"\{(\w+)\}", lambda match: str(ids.get(match.group(1), 1)), template)
                result = await reader.request(method, path, json={})
                attempted += 1
                case = (method, template, result.status_code, result.text[:300])
                assert 400 <= result.status_code < 500, case
                # A task outside the credential's projects is hidden: the authority
                # check answers 404 resource_unavailable instead of disclosing it.
                hidden = result.status_code == 404 and result.json()["detail"].get("code") == "resource_unavailable"
                if result.status_code in {401, 403} or hidden:
                    authority_refusals += 1
                    continue
                public = public_capability(path[len(prefix):], method)
                handler_checked = ((method, template[len(prefix):]) in AGENT_WRITE_ROUTES_WITHOUT_SCOPE
                                   and result.status_code in {404, 422})
                assert public or handler_checked, case
                baseline = await scopeless.request(method, path, json={})
                assert (baseline.status_code, same_agent(baseline.json())) == (result.status_code, same_agent(result.json())), case
                deferred.append((method, template))
    assert attempted > 100
    assert authority_refusals > len(deferred) / 2, deferred
    async with factory() as db:
        assert await db.scalar(select(AgentActor.scopes).where(AgentActor.id == reader_id)) == before
        assert not (await db.scalars(select(CommandAudit).where(CommandAudit.action == "admin_read"))).all()


async def test_each_read_is_audited_with_the_agent_and_the_route(managed_store):
    factory, scenario, _, _ = managed_store
    reader_id, reader_key = await create_agent("audited-reader", [ADMIN_READ_SCOPE])
    async with agent_client(reader_key) as reader:
        assert (await reader.get("/api/agent/model-bindings", params={"include_disabled": "true"})).status_code == 200
        assert (await reader.get(f"/api/iterations/{scenario.iterations[0]}/hierarchy-audit")).status_code == 200
        assert (await reader.get("/api/system-settings")).status_code == 200
    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == reader_id))
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "admin_read").order_by(CommandAudit.id))).all()
    assert [(row.principal_id, row.details["actor_id"], row.details["route"]) for row in rows] == [
        (principal.id, reader_id, "/agent/model-bindings"),
        (principal.id, reader_id, "/iterations/{iteration_id}/hierarchy-audit"),
        (principal.id, reader_id, "/system-settings"),
    ]
    assert all(row.details["method"] == "GET" for row in rows)
    assert "include_disabled" not in json.dumps([row.details for row in rows])
    assert str(scenario.iterations[0]) not in json.dumps([row.details for row in rows])


async def test_grant_and_revoke_are_audited_and_apply_on_the_next_request(managed_store):
    factory, _, _, _ = managed_store
    actor_id, api_key = await create_agent("granted-later", ["planning:read"])
    async with agent_client(api_key) as agent, key_client() as key:
        assert (await agent.get("/api/system-settings")).status_code == 403
        granted = await key.patch(f"/api/agent/actors/{actor_id}", json={"scopes": ["planning:read", ADMIN_READ_SCOPE]},
                                  headers={"X-Command-Reason": "Let the coordinator read settings"})
        assert granted.status_code == 200, granted.text
        assert (await agent.get("/api/system-settings")).status_code == 200
        revoked = await key.patch(f"/api/agent/actors/{actor_id}", json={"scopes": ["planning:read"]})
        assert revoked.status_code == 200, revoked.text
        assert (await agent.get("/api/system-settings")).status_code == 403
    async with factory() as db:
        rows = (await db.scalars(select(CommandAudit).where(
            CommandAudit.action.in_(["agent_admin_read_granted", "agent_admin_read_revoked"])).order_by(CommandAudit.id))).all()
        system = (await db.scalars(select(Principal).where(Principal.kind == "system"))).one()
    assert [(row.action, row.details["actor_id"], row.principal_id) for row in rows] == [
        ("agent_admin_read_granted", actor_id, system.id), ("agent_admin_read_revoked", actor_id, system.id)]
    assert rows[0].reason == "Let the coordinator read settings"
    assert rows[0].details["scopes"] == ["admin:read", "planning:read"]


async def test_the_full_admin_scope_keeps_its_behaviour(managed_store):
    _, admin_key = await create_agent("full-admin", ["admin", ADMIN_READ_SCOPE])
    async with agent_client(admin_key) as agent:
        status = await agent.get("/api/agent/team-setup/status")
        assert status.status_code == 200, status.text
        assert status.json()["can_mutate"] is True


def test_redaction_drops_secret_fields_and_credential_shaped_values():
    payload = {
        "api_key": "abc", "llm": {"has_api_key": True, "api_key_set": True, "max_output_tokens": 3000, "api_key": "x"},
        "github_token": "t", "webhook": {"secret": "s", "has_secret": True, "headers_json": {"Authorization": "Bearer abcdefghij"}},
        "smtp_password": "p", "credential_ref": "sink/member", "credential_sink_ref": "sink", "credentialDelivery": {"state": "x"},
        "catalog_key": "anthropic.model", "actor_key": "primary-pm", "topology_key": "default", "key": "routing.key",
        "usage": {"input_tokens": 12, "output_tokens": 3}, "api_key_hash": "h", "csrf_token": None,
        "notes": ["deploy with pmag_abcdefghijklmnop", "ok"], "private": "-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----",
    }
    redacted = redact_admin_read(payload)
    assert redacted == {
        "llm": {"has_api_key": True, "api_key_set": True, "max_output_tokens": 3000},
        "webhook": {"has_secret": True, "headers_json": {}},
        "catalog_key": "anthropic.model", "actor_key": "primary-pm", "topology_key": "default", "key": "routing.key",
        "usage": {"input_tokens": 12, "output_tokens": 3}, "csrf_token": None,
        "notes": ["deploy with [redacted]", "ok"], "private": "[redacted]",
    }


@pytest.mark.parametrize("name", [
    "APIKeys", "apiKey", "x-api-key", "sshKey", "ssh_key", "PrivateKey", "userPwd", "pwd", "auth", "auth_header", "jwt",
    "idJwt", "bearer", "bearerValue", "signature", "webhookSignature", "clientSecret", "refreshToken", "Cookie", "otp",
    "credentialRef", "passphrase",
])
def test_secret_names_match_whatever_their_case_and_separators(name):
    assert secret_field_name(name)


@pytest.mark.parametrize("name", ["catalog_key", "actorKey", "topology_key", "key", "author", "authority", "display_name",
                                  "keyboard", "passed", "otpimal"])
def test_ordinary_names_are_kept(name):
    assert not secret_field_name(name)


def test_secret_named_fields_holding_objects_go_whole():
    payload = {"Credentials": {"user": "u", "nested": {"value": "v"}}, "apiKeys": [{"id": 1, "value": "abc"}],
               "authHeader": {"scheme": "Basic"}, "sshKey": {"fingerprint": "SHA256:abc"},
               "headers": {"X-Api-Key": {"value": "k"}, "Accept": "application/json"}, "has_api_key": True}
    assert redact_admin_read(payload) == {"headers": {"Accept": "application/json"}, "has_api_key": True}


@pytest.mark.parametrize(("text", "leaked"), [
    ("charged with sk_live_51HabcdEFGhijkLMNop", "sk_live_51HabcdEFGhijkLMNop"),
    ("test key rk_test_abcdefgh12345678 set", "rk_test_abcdefgh12345678"),
    ("aws AKIAIOSFODNN7EXAMPLE configured", "AKIAIOSFODNN7EXAMPLE"),
    ("session ASIAY34FZKBOKMUTVV7A expires", "ASIAY34FZKBOKMUTVV7A"),
    ("got eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U back",
     "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"),
    ("Authorization: Basic dXNlcjpwYXNzd29yZA==", "dXNlcjpwYXNzd29yZA=="),
    ("Authorization: Bearer abcdefghij.klmnop", "abcdefghij.klmnop"),
    ("login password=hunter2secret now", "hunter2secret"),
    ("with token: tok-12345678 ok", "tok-12345678"),
    ("retry secret=\"quoted value\"", "quoted value"),
    ("set DB_PASSWORD='p@ss w0rd'", "p@ss w0rd"),
    ("call ?api_key=abc123&page=2", "abc123"),
    ("json {\"client_secret\": \"cs-value\"}", "cs-value"),
    ("clone https://deploy:s3cr3tpass@git.example.com/repo.git", "s3cr3tpass"),
    ("notify https://hooks.slack.com/services/T000/B000/XXXXXXXXXXXXXXXX", "XXXXXXXXXXXXXXXX"),
    ("notify https://discord.com/api/webhooks/123/abcDEF", "abcDEF"),
    ("whsec_abcdefgh12345678 signing", "whsec_abcdefgh12345678"),
])
def test_credentials_in_free_text_are_replaced(text, leaked):
    redacted = redact_admin_read({"message": text, "events": [{"line": text}]})
    assert leaked not in json.dumps(redacted), redacted
    assert "[redacted]" in redacted["message"]


@pytest.mark.parametrize("text", [
    "Basic settings were applied", "The author: Bob", "Basic Configuration", "https://git.example.com/repo.git",
    "used 1200 input tokens", "task 42 resolved",
])
def test_ordinary_text_is_kept(text):
    assert redact_admin_read(text) == text


def test_url_user_information_keeps_the_host():
    assert redact_admin_read("https://deploy:pw@git.example.com/repo") == "https://[redacted]@git.example.com/repo"


def test_admin_read_is_not_preset_drift():
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    actor = AgentActor(scopes=json.dumps([*ROLE_SCOPE_PRESETS["pm-v1"], ADMIN_READ_SCOPE]))
    assert preset_scopes_missing(actor, "pm-v1") is False
    # It is an extra an apply keeps without confirmation: it only reads.
    assert extra_scopes_held(actor, "pm-v1") == ((ADMIN_READ_SCOPE,), ())


# Agent admin reads behind the admin actor (the roster), the run trace rule and the team read.
PERSON_REFUSED_READS = {
    "/api/agent/actors": "ask_for_workspace_admin",
    "/api/agent/runs/999999": "ask_for_workspace_admin",
    "/api/agent/team-setup/topology": "ask_for_workspace_role",
    "/api/agent/model-catalog": "ask_for_workspace_admin",
    "/api/agent/model-catalog/some-model": "ask_for_workspace_admin",
}


def assert_role_refusal(response, kind, principal_id=None):
    assert response.status_code == 403, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "workspace_role_required", detail
    assert detail["next_step"]["kind"] == kind and detail["next_step"]["authority"] == "workspace_owner"
    assert detail.get("principal_id") == principal_id


async def test_a_signed_in_person_without_the_role_gets_403_and_no_credential_still_gets_401(managed_store):
    factory, _, tokens, people = managed_store
    async with factory() as db:
        from app.models.identity import WorkspaceMembership
        db.add(WorkspaceMembership(principal_id=people[1], role="member"))
        await db.commit()
    async with session_client(tokens[0]) as project_editor, session_client(tokens[1]) as member:
        for path, kind in PERSON_REFUSED_READS.items():
            assert_role_refusal(await project_editor.get(path), kind, people[0])
        # A workspace member reads the team but not the roster, a run trace or the model catalog.
        assert (await member.get("/api/agent/team-setup/topology")).status_code == 200
        for path in ("/api/agent/actors", "/api/agent/runs/999999", "/api/agent/model-catalog"):
            assert_role_refusal(await member.get(path), "ask_for_workspace_admin", people[1])
    async with (client() as anonymous, session_client("z" * 43) as unknown_session,
                agent_client("pmag_not-a-real-agent-key") as unknown_key):
        for path in PERSON_REFUSED_READS:
            for caller in (anonymous, unknown_session, unknown_key):
                refused = await caller.get(path)
                assert refused.status_code == 401, (path, refused.text)


async def test_a_trusted_local_browser_without_admin_access_gets_403_for_the_roster(local_store):
    async with client() as browser:
        assert_role_refusal(await browser.get("/api/agent/actors"), "ask_for_workspace_admin")
        assert_role_refusal(await browser.get("/api/agent/model-catalog"), "ask_for_workspace_admin")
        assert (await browser.get("/api/agent/team-setup/topology")).status_code == 200


def _uses(dependant, call):
    return any(item.call is call or _uses(item, call) for item in dependant.dependencies)


def _catalog_principal_operations():
    from app.routers.agent_catalog import get_model_catalog_principal
    from tests.support.routes import api_operations
    found = sorted({(method, path) for path, method, route in api_operations()
                    if method != "HEAD" and _uses(route.dependant, get_model_catalog_principal)})
    assert len(found) >= 26, found
    return found


CATALOG_PRINCIPAL_OPERATIONS = _catalog_principal_operations()


@pytest.mark.parametrize(("method", "path"), CATALOG_PRINCIPAL_OPERATIONS)
async def test_every_catalog_router_route_tells_the_local_browser_whom_to_ask(local_store, method, path):
    async with client() as browser:
        refused = await browser.request(method, concrete(path.removeprefix("/api"), {}), json={})
    assert_role_refusal(refused, "ask_for_workspace_admin")


@pytest.mark.parametrize(("method", "path"), CATALOG_PRINCIPAL_OPERATIONS)
async def test_every_catalog_router_route_answers_401_without_a_credential_when_managed(managed_store, method, path):
    async with client() as anonymous:
        refused = await anonymous.request(method, concrete(path.removeprefix("/api"), {}), json={})
    assert refused.status_code == 401, refused.text
