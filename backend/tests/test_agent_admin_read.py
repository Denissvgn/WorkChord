"""The admin:read agent scope: listed admin reads with an agent's own key, redacted, audited, never writes."""

import json
import re

import httpx
import pytest
from fastapi.routing import APIRoute
from sqlalchemy import select
from starlette.requests import Request

from app.admin_read import ADMIN_READ_ROUTES, ADMIN_READ_SCOPE, admin_read_route, redact_admin_read
from app.authority import Authority
from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentRunEvent
from app.models.identity import CommandAudit, Principal
from app.models.outbound_webhook import OutboundWebhookTarget
from app.schemas.agent import SUPPORTED_AGENT_SCOPES
from app.services.agent_team_setup_service import preset_scopes_held
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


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


def api_routes():
    """Every API route of the app as (full path, route), through included routers."""
    for included in app.routes:
        original_router = getattr(included, "original_router", None)
        candidates = [included] if original_router is None else original_router.routes
        prefix = "" if original_router is None else included.include_context.prefix
        for route in candidates:
            if isinstance(route, APIRoute):
                yield f"{prefix}{route.path}", route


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
    admin_only = {"/auth/principals", "/system-settings", "/email-settings", "/scheduling-rules", "/outbound-webhooks/targets",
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


async def test_the_scope_never_satisfies_a_write(managed_store):
    """Every route of the app with a method other than GET refuses an agent that holds only admin:read."""
    factory, _, _, _ = managed_store
    reader_id, reader_key = await create_agent("write-probe", [ADMIN_READ_SCOPE])
    async with factory() as db:
        before = await db.scalar(select(AgentActor.scopes).where(AgentActor.id == reader_id))
    attempted = 0
    async with agent_client(reader_key) as reader:
        for template, route in api_routes():
            for method in sorted(route.methods - {"GET", "HEAD"}):
                path = re.sub(r"\{(\w+)\}", "1", template)
                result = await reader.request(method, path, json={})
                attempted += 1
                assert result.status_code >= 400, (method, template, result.status_code, result.text)
                assert result.status_code < 500, (method, template, result.status_code, result.text)
    assert attempted > 100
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


def test_admin_read_is_not_preset_drift():
    actor = AgentActor(scopes=json.dumps(["planning:read", "planning:write", ADMIN_READ_SCOPE]))
    assert preset_scopes_held(actor) == {"planning:read", "planning:write"}
