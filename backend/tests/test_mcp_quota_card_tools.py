"""MCP tools for supplier quota, model capacity and model cards: same content and authority as the HTTP reads."""

import json
from decimal import Decimal
from datetime import timedelta

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from sqlalchemy import select, update

from app import mcp_server
from app.config import get_settings
from app.maintenance import scope_requirement_is_mutating
from app.models.agent import AgentActor, AgentModelBinding
from app.models.supplier_quota import SupplierQuotaWindow, SupplierQuotaWindowState
from app.schemas.agent_team_setup import ROLE_SCOPE_PRESET_BY_ROLE, ROLE_SCOPE_PRESETS
from app.services import supplier_capacity_service
from app.services.agent_service import hash_api_key
from app.services.supplier_quota_service import QUOTA_REPORT_SCOPES
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_supplier_quota import (  # noqa: F401  (fixtures and helpers)
    CATALOG_KEY,
    NOW,
    OPERATOR,
    PM,
    PM_KEY,
    _client,
    _measurement,
    _store,
    _subscription_account,
    _worker,
    clock,
    operator_key,
)

AUTHOR_KEY = "mcp-card-author-fixture"
CARD = {
    "key": "example-large",
    "name": "Example Large",
    "provider": "Example",
    "tier_label": "Frontier",
    "api_model_ids": ["example-large-2026-11"],
    "weights": "closed",
    "pricing": {"currency": "USD", "input_per_million": 5.0, "output_per_million": 25.0},
    "context_window": 1000000,
    "max_output_tokens": 64000,
    "modalities": ["text"],
    "domain_strengths": [{"domain": "coding", "role": "default"}],
    "highlights": ["Reads long contexts"],
    "verdict": "Use for hard tasks.",
    "sources": [{"title": "Vendor page", "url": "https://example.com/models/large"}],
    "verified_on": "2026-12-01",
    "catalog_keys": [CATALOG_KEY],
}


@pytest.fixture
def mcp_store(delivery_store):  # noqa: F811
    mcp_server.set_mcp_session_factory(delivery_store[0])
    yield delivery_store
    mcp_server.reset_mcp_session_factory()


async def call(name, key, **arguments):
    token = mcp_server._http_agent_key.set(key)
    try:
        result = await mcp_server.mcp.call_tool(name, arguments)
    finally:
        mcp_server._http_agent_key.reset(token)
    value = result[1] if isinstance(result, tuple) else json.loads(result[0].text)
    return value["result"] if isinstance(value, dict) and set(value) == {"result"} else value


async def refusal(name, key, **arguments):
    with pytest.raises(ToolError) as caught:
        await call(name, key, **arguments)
    return str(caught.value)


async def _author(factory):
    async with factory() as db:
        db.add(AgentActor(name="card-author", display_name="Card author", role="pm",
                          api_key_hash=hash_api_key(AUTHOR_KEY), scopes='["planning:read", "catalog:write"]'))
        await db.commit()


async def _role_scopes(factory, scenario):
    """Give the scenario's worker and verifier the scopes their role preset grants."""
    async with factory() as db:
        for actor_id, role in zip(scenario.actors, ("worker", "verifier"), strict=True):
            scopes = ROLE_SCOPE_PRESETS[ROLE_SCOPE_PRESET_BY_ROLE[role]]
            await db.execute(update(AgentActor).where(AgentActor.id == actor_id).values(scopes=json.dumps(scopes)))
        await db.commit()


def _detail(message):
    return json.loads(message[message.index("{"):])


def _command(tag):
    return {"idempotency_key": f"mcp-{tag}", "rationale": "Keep the model reference current.",
            "correlation_id": f"correlation-{tag}"}


def _without_clock(value):
    """Drop the fields that read the wall clock between two reads."""
    if isinstance(value, dict):
        return {k: _without_clock(v) for k, v in value.items() if k not in {"computed_at", "age_seconds"}}
    if isinstance(value, list):
        return [_without_clock(item) for item in value]
    return value


async def test_the_tools_are_listed_with_their_read_and_write_hints():
    tools = {tool.name: tool for tool in await mcp_server.mcp.list_tools()}
    reads = ("agent_get_supplier_quota", "agent_get_model_capacity", "agent_list_model_cards", "agent_get_model_card")
    writes = ("agent_report_supplier_quota", "agent_create_model_card")
    for name in reads:
        assert tools[name].annotations.readOnlyHint is True and tools[name].annotations.openWorldHint is False
    for name in writes:
        assert tools[name].annotations.readOnlyHint is False and tools[name].annotations.destructiveHint is False


async def test_a_worker_reports_a_measurement_and_a_pm_reads_the_same_quota_and_capacity_as_http(
        mcp_store, clock, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _role_scopes(factory, scenario)
    worker_key = scenario.actor_keys[0]
    session_end = (NOW + timedelta(hours=2)).isoformat()
    async with _client() as client:
        unassigned = await call("agent_report_supplier_quota", worker_key, payload=_measurement("90"))
        assert unassigned["quota_recorded"] is False
        assert unassigned["reason"] == "supplier_account_not_set"
        assert unassigned["next_step"]["kind"] == "assign_supplier_account"
        assigned = await _subscription_account(factory, [scenario.actors[0]])
        reported = await call("agent_report_supplier_quota", worker_key,
                              payload=_measurement("40", session_limited_until=session_end))
        assert reported["quota_recorded"] is True and reported["account_created"] is False
        assert reported["session_limited_until"] is not None
        account = reported["account"]
        assert account["id"] == assigned
        assert account["windows"][0]["state"]["used"] in {"40", "40.0", "40.000000"} or float(
            account["windows"][0]["state"]["used"]) == 40

        quota = await call("agent_get_supplier_quota", PM["X-Agent-API-Key"])
        http_quota = await client.get("/api/supplier-accounts", headers=PM)
        assert http_quota.status_code == 200
        assert _without_clock(quota) == _without_clock(http_quota.json())
        one = await call("agent_get_supplier_quota", PM_KEY, account_id=account["id"])
        http_one = await client.get(f"/api/supplier-accounts/{account['id']}", headers=PM)
        assert _without_clock(one) == _without_clock(http_one.json())

        capacity = await call("agent_get_model_capacity", PM_KEY)
        http_capacity = await client.get("/api/supplier-capacity", headers=PM)
        assert http_capacity.status_code == 200
        assert _without_clock(capacity) == _without_clock(http_capacity.json())
        observations = [item["observation"] for item in capacity["agents"]] + [
            item["observation"] for item in one["windows"]]
        # Only the account read runs on the fixed clock here; the capacity read sees the week as over.
        assert {item["state"] for item in observations} == {"current", "reset"}
        narrowed = await call("agent_get_model_capacity", PM_KEY, catalog_key=CATALOG_KEY, actor_id=scenario.actors[0])
        http_narrowed = await client.get(
            f"/api/supplier-capacity?catalog_key={CATALOG_KEY}&actor_id={scenario.actors[0]}", headers=PM)
        assert _without_clock(narrowed) == _without_clock(http_narrowed.json())

        # A later measurement without a session limit clears it.
        clock(hours=3)
        later = await call("agent_report_supplier_quota", worker_key,
                           payload=_measurement("46", observed=NOW + timedelta(hours=3)))
        assert later["session_limited_until"] is None


async def test_a_bad_measurement_is_refused_with_the_http_code(mcp_store, clock, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _role_scopes(factory, scenario)
    future = _measurement("10", observed=NOW + timedelta(days=2))
    async with _client() as client:
        http = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario), json=future)
    assert http.status_code == 422
    message = await refusal("agent_report_supplier_quota", scenario.actor_keys[0], payload=future)
    assert _detail(message) == http.json()["detail"]


async def test_every_role_preset_reports_its_usage_and_the_report_is_a_fenced_mutation(
        mcp_store, clock, operator_key, monkeypatch):
    assert scope_requirement_is_mutating(mcp_server.QUOTA_REPORT_SCOPES)
    for preset in ROLE_SCOPE_PRESETS.values():
        assert set(preset) & set(mcp_server.QUOTA_REPORT_SCOPES), preset
    factory, scenario, _ = mcp_store
    _, pm_id, entry_id, _ = await _store(factory, scenario)
    worker_key, verifier_key = scenario.actor_keys
    # Without a write scope the report is refused and the refusal names what is needed.
    async with factory() as db:
        await db.execute(update(AgentActor).where(AgentActor.id == scenario.actors[0]).values(scopes='["tasks:read"]'))
        await db.commit()
    message = await refusal("agent_report_supplier_quota", worker_key, payload=_measurement("5"))
    assert "work:execute" in message and "verification:write" in message and "planning:write" in message

    await _role_scopes(factory, scenario)
    async with factory() as db:
        await db.execute(update(AgentActor).where(AgentActor.id == pm_id).values(
            scopes=json.dumps(ROLE_SCOPE_PRESETS[ROLE_SCOPE_PRESET_BY_ROLE["pm"]])))
        db.add(AgentModelBinding(actor_id=pm_id, model_catalog_id=entry_id, is_default=True))
        await db.commit()
    await _subscription_account(factory, [*scenario.actors, pm_id])
    for key in (worker_key, verifier_key, PM_KEY):
        reported = await call("agent_report_supplier_quota", key, payload=_measurement("12"))
        assert reported["quota_recorded"] is True, key

    # In maintenance mode the report is refused before any transaction, like every MCP mutation.
    monkeypatch.setenv("MAINTENANCE_MODE", "read-only-maintenance")
    get_settings.cache_clear()
    try:
        fenced = await refusal("agent_report_supplier_quota", worker_key, payload=_measurement("13"))
    finally:
        monkeypatch.setenv("MAINTENANCE_MODE", "off")
        get_settings.cache_clear()
    assert "maintenance_mode" in fenced


@pytest.mark.parametrize("scopes", [(), ("tasks:read",), ("planning:read", "team:read"), ("verification:read",)]
                         + [(scope,) for scope in QUOTA_REPORT_SCOPES],
                         ids=lambda scopes: "+".join(scopes) or "none")
async def test_rest_and_mcp_make_the_same_usage_report_decision(mcp_store, clock, operator_key, scopes):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _subscription_account(factory, [scenario.actors[0]])
    key = scenario.actor_keys[0]
    async with factory() as db:
        await db.execute(update(AgentActor).where(AgentActor.id == scenario.actors[0]).values(scopes=json.dumps(list(scopes))))
        await db.commit()
    async with _client() as client:
        http = await client.post("/api/agent/supplier-quota/measurements", headers={"X-Agent-API-Key": key},
                                 json=_measurement("12"))
    try:
        mcp_reply = await call("agent_report_supplier_quota", key,
                               payload=_measurement("13", observed=NOW + timedelta(minutes=1)))
        mcp_refusal = None
    except ToolError as caught:
        mcp_reply, mcp_refusal = None, _detail(str(caught))

    refused_over_rest = http.status_code == 403
    assert refused_over_rest == (mcp_refusal is not None), (scopes, http.status_code, mcp_refusal)
    if refused_over_rest:
        # One refusal: the same code, message and next step on both transports.
        assert http.json()["detail"] == mcp_refusal
        assert mcp_refusal["code"] == "agent_permission_denied"
        assert mcp_refusal["next_step"]["kind"] == "grant_quota_report_scope"
        assert not set(scopes) & set(QUOTA_REPORT_SCOPES)
    else:
        assert http.status_code == 200 and mcp_reply["quota_recorded"] is True
        assert set(scopes) & set(QUOTA_REPORT_SCOPES)


async def test_quota_and_capacity_reads_name_the_missing_scope(mcp_store, clock, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    worker_key = scenario.actor_keys[0]
    message = await refusal("agent_get_supplier_quota", worker_key)
    assert "planning:read" in message
    # Capacity of other agents, accounts or models needs the planning scope; a worker's own does not.
    assert "planning:read" in await refusal("agent_get_model_capacity", worker_key, catalog_key=CATALOG_KEY)
    # An unauthenticated call is refused before any read.
    assert "agent_authentication_failed" in await refusal("agent_get_supplier_quota", "")


async def test_cards_are_created_and_read_with_the_http_content_and_filters(mcp_store, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _author(factory)
    created = await call("agent_create_model_card", AUTHOR_KEY, payload=CARD, **_command("create"))
    assert created["target_type"] == "model_card" and created["authoritative_revision"] == 1
    other = {**CARD, "key": "example-small", "name": "Example Small", "provider": "Other",
             "pricing": {"currency": "USD", "input_per_million": 1.0, "output_per_million": 4.0},
             "catalog_keys": [], "domain_strengths": [{"domain": "review", "role": "default"}]}
    other["pricing"] = {**other["pricing"], "effective_date": "2026-12-01", "effective_until": "2026-12-31"}
    other["domain_strengths"] = [{"domain": "review", "title": "Code review", "role": "default"}]
    other["benchmarks"] = [{"name": "Suite", "score": 50, "unit": "percent", "source_kind": "vendor"}]
    await call("agent_create_model_card", AUTHOR_KEY, payload=other, **_command("second"))

    async with _client() as client:
        listed = await call("agent_list_model_cards", PM_KEY)
        http_listed = await client.get("/api/agent/model-cards", headers=PM)
        assert http_listed.status_code == 200
        assert listed == http_listed.json() and [card["key"] for card in listed] == ["example-large", "example-small"]
        for query, arguments in (
            ("provider=other", {"provider": "other"}),
            ("domain=review", {"domain": "review"}),
            ("modality=text", {"modality": "text"}),
            ("max_input_price=2", {"max_input_price": "2"}),
            ("max_output_price=30", {"max_output_price": "30"}),
            (f"catalog_key={CATALOG_KEY}", {"catalog_key": CATALOG_KEY}),
        ):
            http = await client.get(f"/api/agent/model-cards?{query}", headers=PM)
            assert await call("agent_list_model_cards", PM_KEY, **arguments) == http.json(), query
        one = await call("agent_get_model_card", PM_KEY, card_key=" Example-Large ")
        http_one = await client.get("/api/agent/model-cards/example-large", headers=PM)
        assert one == http_one.json() and one["catalog_keys"] == [CATALOG_KEY]
        small = await call("agent_get_model_card", PM_KEY, card_key="example-small")
        assert small["benchmarks"][0]["as_of"] is None and small["pricing"]["effective_until"] == "2026-12-31"
        assert small["domain_strengths"] == [{"domain": "review", "title": "Code review", "role": "default", "note": None}]
        assert "agent_resource_not_found" in await refusal("agent_get_model_card", PM_KEY, card_key="absent")


async def test_creating_a_card_needs_the_catalog_scope_and_refuses_what_http_refuses(mcp_store, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _author(factory)
    denied = await refusal("agent_create_model_card", PM_KEY, payload=CARD, **_command("denied"))
    assert "agent_permission_denied" in denied and "catalog:write" in denied
    assert await call("agent_list_model_cards", scenario.actor_keys[0]) == []

    await call("agent_create_model_card", AUTHOR_KEY, payload=CARD, **_command("first"))
    duplicate = await refusal("agent_create_model_card", AUTHOR_KEY, payload=CARD, **_command("again"))
    assert _detail(duplicate)["code"] == "model_card_exists"
    unknown = await refusal("agent_create_model_card", AUTHOR_KEY,
                            payload={**CARD, "key": "linked", "catalog_keys": ["absent.model.high"]},
                            **_command("unknown"))
    assert _detail(unknown)["code"] == "model_card_refused"
    assert "catalog_keys" in unknown
    invalid = await refusal("agent_create_model_card", AUTHOR_KEY, payload={**CARD, "key": "bad", "name": ""},
                            **_command("invalid"))
    assert "agent_validation_error" in invalid
    backwards = {**CARD, "key": "backwards", "pricing": {
        "input_per_million": 1, "output_per_million": 2, "effective_date": "2026-12-10", "effective_until": "2026-12-09"}}
    ended = await refusal("agent_create_model_card", AUTHOR_KEY, payload=backwards, **_command("backwards"))
    assert _detail(ended)["code"] == "agent_validation_error"
    [error] = _detail(ended)["errors"]
    assert (error["loc"], error["type"]) == (["pricing"], "value_error")
    assert "effective_until must not be before effective_date" in error["msg"]
    assert set(error) == {"type", "loc", "msg"}


async def test_validation_refusals_carry_the_same_type_loc_and_msg_over_mcp_and_http(mcp_store, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    await _author(factory)
    backwards = {**CARD, "key": "backwards", "pricing": {
        "input_per_million": 1, "output_per_million": 2, "effective_date": "2026-12-10", "effective_until": "2026-12-09"}}
    async with _client() as client:
        http = await client.post("/api/agent/model-cards", json=backwards, headers={
            "X-Agent-API-Key": AUTHOR_KEY, "Idempotency-Key": "http-backwards",
            "X-Agent-Rationale": "Keep the model reference current.", "X-Correlation-ID": "http-backwards"})
    assert http.status_code == 422, http.text
    ended = await refusal("agent_create_model_card", AUTHOR_KEY, payload=backwards, **_command("backwards"))
    mcp_errors = _detail(ended)["errors"]

    def comparable(errors, prefix):
        return [(error["type"], error["loc"][prefix:], error["msg"]) for error in errors]

    # The HTTP location starts at the request body; the MCP tool validates the payload itself.
    assert http.json()["detail"][0]["loc"][0] == "body"
    assert comparable(mcp_errors, 0) == comparable(http.json()["detail"], 1)


def test_a_validation_context_holding_an_exception_does_not_reach_the_refusal():
    from pydantic import BaseModel, field_validator
    from pydantic import ValidationError as PydanticValidationError

    class Window(BaseModel):
        start: int

        @field_validator("start")
        @classmethod
        def positive(cls, value):
            if value < 0:
                raise ValueError("start must not be negative")
            return value

    with pytest.raises(PydanticValidationError) as caught:
        Window(start=-1)
    assert isinstance(caught.value.errors(include_url=False)[0]["ctx"]["error"], ValueError)
    payload = json.loads(mcp_server._structured_tool_error(caught.value))
    assert payload["code"] == "agent_validation_error"
    assert payload["errors"] == [{"type": "value_error", "loc": ["start"], "msg": "Value error, start must not be negative"}]


async def test_card_reads_refuse_the_input_http_refuses(mcp_store, operator_key):
    factory, scenario, _ = mcp_store
    await _store(factory, scenario)
    for arguments in ({"max_input_price": "-1"}, {"max_output_price": "-0.5"}, {"provider": "x" * 121},
                      {"domain": "x" * 81}, {"modality": "x" * 121}, {"catalog_key": "x" * 121}):
        await refusal("agent_list_model_cards", PM_KEY, **arguments)
    for arguments in ({"account_id": 0}, {"actor_id": 0}, {"catalog_key": ""}):
        await refusal("agent_get_model_capacity", PM_KEY, **arguments)
    await refusal("agent_get_supplier_quota", PM_KEY, account_id=0)


async def _api_scenario(factory, scenario):
    """An API account with two bound agents holding different allocations."""
    from tests.test_supplier_cost_limits import _allocate, _api_account

    await _store(factory, scenario)
    first, second = scenario.actors[0], scenario.actors[1]
    account_id = await _api_account(factory, [first, second], limit="100", charge="10")
    await _allocate(factory, account_id, first, "40")
    await _allocate(factory, account_id, second, "35")
    return account_id, first, second


async def test_a_worker_sees_only_its_own_allocation_and_agent_in_the_measurement_response(
        mcp_store, clock, operator_key):
    factory, scenario, _ = mcp_store
    account_id, first, second = await _api_scenario(factory, scenario)
    await _role_scopes(factory, scenario)
    body = _measurement("10")
    async with _client() as client:
        http = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario), json=body)
        assert http.status_code == 200, http.text
        via_mcp = await call("agent_report_supplier_quota", scenario.actor_keys[0], payload=body)
        for account in (http.json()["account"], via_mcp["account"]):
            assert [item["id"] for item in account["actors"]] == [first]
            limits = account["cost_limits"]
            assert [item["actor_id"] for item in limits["allocations"]] == [first]
            assert limits["allocations"][0]["remaining"] is not None
            assert limits["allocations"][0]["share_of_total_percent"] is None
            assert all(limits[key] is None for key in ("total", "spent", "remaining", "allocated", "unallocated",
                                                       "allocated_percent", "min_reservation"))
            assert account["min_reservation"] is None and account["default_run_charge"] is None
            assert all(window["limit"] is None for window in account["windows"])
            assert str(second) not in json.dumps(account["limit_notices"])
        pm = (await client.get(f"/api/supplier-accounts/{account_id}", headers=PM)).json()
        assert sorted(item["actor_id"] for item in pm["cost_limits"]["allocations"]) == sorted([first, second])
        assert pm["cost_limits"]["total"] is not None and len(pm["actors"]) == 2


async def test_a_worker_reads_its_own_capacity_and_nobody_elses(mcp_store, clock, operator_key, monkeypatch):
    factory, scenario, _ = mcp_store
    # The capacity read has its own clock: keep it in the week that the accounts are set up in.
    monkeypatch.setattr(supplier_capacity_service, "utc_now", clock)
    account_id, first, second = await _api_scenario(factory, scenario)
    worker_key = scenario.actor_keys[0]
    async with _client() as client:
        http = await client.get("/api/supplier-capacity", headers=_worker(scenario))
        assert http.status_code == 200, http.text
        mine = http.json()
        assert mine["models"] == [] and [item["actor_id"] for item in mine["agents"]] == [first]
        agent = mine["agents"][0]
        assert agent["allocation_remaining"] is not None and agent["account_remaining_units"] is None
        assert "available_hours" in agent
        assert agent["limited_by"] is None and Decimal(agent["available_units"]) == 40
        assert _without_clock(await call("agent_get_model_capacity", worker_key)) == _without_clock(mine)
        own = await client.get(f"/api/supplier-capacity?actor_id={first}", headers=_worker(scenario))
        assert own.status_code == 200
        for query in (f"actor_id={second}", f"account_id={account_id}", f"catalog_key={CATALOG_KEY}"):
            other = await client.get(f"/api/supplier-capacity?{query}", headers=_worker(scenario))
            assert other.status_code == 403, query
            assert "planning:read" in other.text
        assert "planning:read" in await refusal("agent_get_model_capacity", worker_key, actor_id=second)
        # The PM read is unchanged: both agents, with the account amounts.
        pm = (await client.get("/api/supplier-capacity", headers=PM)).json()
        assert {item["actor_id"] for item in pm["agents"]} >= {first, second}

        # When the account's remainder is the tighter limit, the worker is told so without the amount.
        async with factory() as db:
            state = await db.scalar(select(SupplierQuotaWindowState).join(
                SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(
                SupplierQuotaWindow.account_id == account_id))
            state.used = Decimal("80")
            await db.commit()
        tight = (await client.get("/api/supplier-capacity", headers=_worker(scenario))).json()["agents"][0]
        assert tight["limited_by"] == "account" and Decimal(tight["available_units"]) == 40
        assert tight["account_remaining_units"] is None
        pm_tight = next(item for item in (await client.get("/api/supplier-capacity", headers=PM)).json()["agents"]
                        if item["actor_id"] == first)
        assert Decimal(pm_tight["available_units"]) == 20 and pm_tight["limited_by"] is None
        assert (await client.get("/api/supplier-accounts", headers=_worker(scenario))).status_code == 403
