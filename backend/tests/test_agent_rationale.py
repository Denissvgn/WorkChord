"""A command reason in any language reaches the server in ``X-Agent-Rationale-Base64`` and is stored as typed."""

from __future__ import annotations

import base64
import json
import logging
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import httpx
import pytest
from sqlalchemy import func, select

from app import mcp_server
from app.config import get_settings
from app.main import app
from app.models.agent import (
    AgentActor,
    AgentIdempotencyRecord,
    AgentTaskAssignment,
    AgentTeamApplyRun,
    TaskEvent,
    TaskRoutingAssessment,
)
from app.models.project import ProjectUpdateEntry
from app.models.routing_qualification import RoutingQualificationKey, RoutingQualificationKeyRevision
from app.models.task import Task
from app.routers import agent as agent_router
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.services.agent_routing_service import AgentRoutingService
from app.services.agent_service import hash_api_key
from app.utils import command_reason
from app.utils.agent_rationale import decode_agent_rationale
from tests.test_agent_rationale_replay import _apply_request, _normalized
from tests.test_agent_team_setup import example_payload
from tests.test_agent_team_setup_stored_contract import store_team
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)

ENCODED = "X-Agent-Rationale-Base64"
PLAIN = "X-Agent-Rationale"
RUSSIAN = "Проверили вручную, можно применять"
KEY = "agent-rationale-operator-key"
NO_SCOPE_KEY = "agent-rationale-no-scope-key"
# The words of the server's own answer to an empty reason, by which the page tells it (see frontend/src/utils/apiError.ts).
UI_FIXTURE = Path(__file__).resolve().parents[2] / "frontend" / "src" / "test" / "fixtures" / "agentReasonRefusals.json"


def encoded(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).rstrip(b"=").decode("ascii")


def b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


# --- The decoder --------------------------------------------------------------


@pytest.mark.parametrize("text", [
    "", "п", RUSSIAN, "Checked вручную: модель v2, ок", "«», “”, '' and \"\"", "Approved 👍 for the run 🚀",
    "plain ASCII goes through too", "a\u200eb\u200fc\u061cd", "\ufeffx\u200dy\ufe0f\ue000\U000e0001\uffff",
])
def test_the_decoder_returns_the_encoded_text(text):
    assert decode_agent_rationale(encoded(text)) == text


@pytest.mark.parametrize("value", [
    "0J8=",  # padding
    "0J+/", "0J 8", "0J%8", "Причина", "0J8\n",  # another alphabet
    "0J8QQ",  # length 1 mod 4
    "YR", "0J9",  # bits no byte uses
    b64(b"\xff"), b64(b"ab\xd0"), b64(b"\xed\xa0\x80"), b64(b"\xc0\xaf"),  # not UTF-8, a surrogate, an overlong form
])
def test_a_broken_encoding_is_refused(value):
    with pytest.raises(Exception) as refused:
        decode_agent_rationale(value)
    assert refused.value.status_code == 400
    assert refused.value.detail["code"] == "agent_rationale_malformed"
    assert refused.value.detail["message"].startswith(f"{ENCODED} cannot be used: ")


@pytest.mark.parametrize("character", ["\x80", "\x85", "\x9f", "\u2028", "\u2029", "\u202a", "\u202e", "\u2066", "\u2069"])
def test_an_unprintable_character_is_refused(character):
    with pytest.raises(Exception) as refused:
        decode_agent_rationale(encoded(f"ab{character}cd"))
    assert refused.value.detail["code"] == "agent_rationale_unprintable"


def test_the_refused_characters_are_those_of_the_command_reason_without_the_controls_the_command_rules_refuse():
    refused_here = set()
    for point in range(sys.maxunicode + 1):
        if 0xD800 <= point <= 0xDFFF:
            continue
        try:
            decode_agent_rationale(encoded(chr(point)))
        except Exception:
            refused_here.add(point)
    by_the_command_rules = set(range(32)) | {127}
    refused_there = {point for point in range(sys.maxunicode + 1) if command_reason._UNPRINTABLE.match(chr(point))}
    assert refused_here | by_the_command_rules == refused_there
    assert not refused_here & by_the_command_rules


# --- Over HTTP ------------------------------------------------------------------


async def _actors(factory) -> None:
    from app.schemas.agent import SUPPORTED_AGENT_SCOPES

    async with factory() as db:
        db.add_all([
            AgentActor(name="rationale-operator", display_name="Rationale operator", role="pm",
                       api_key_hash=hash_api_key(KEY), scopes=json.dumps(sorted(SUPPORTED_AGENT_SCOPES))),
            AgentActor(name="rationale-no-scope", display_name="No scope", role="worker",
                       api_key_hash=hash_api_key(NO_SCOPE_KEY), scopes="[]"),
        ])
        await db.commit()


def client(**headers) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test",
                             headers={"X-Agent-API-Key": KEY, **headers})


def command(key: str, reason: str | None = None, *, plain: str | bytes | None = None) -> list[tuple[str, Any]]:
    """The command headers with a reason, encoded unless ``plain`` is given."""
    headers: list[tuple[str, Any]] = [("Idempotency-Key", key), ("X-Correlation-ID", key)]
    if plain is not None:
        return [*headers, (PLAIN, plain)]
    return [*headers, (PLAIN, ""), (ENCODED, encoded(reason or ""))]


# The 60 routes that take the header, as the application describes itself.
ROUTES = sorted(
    (method.upper(), path)
    for path, operations in app.openapi()["paths"].items()
    for method, operation in operations.items()
    if any(item["in"] == "header" and item["name"] == PLAIN for item in operation.get("parameters", []))
)
EXAMPLE = example_payload()
BODIES: dict[tuple[str, str], dict[str, Any]] = {
    ("POST", "/api/agent/assignments"): {"task_id": 1, "actor_id": 1, "expected_task_version": 1},
    ("PATCH", "/api/agent/assignments/{assignment_id}"): {"expected_queue_revision": 1},
    ("POST", "/api/agent/me/reviews/verdict"): {"assignment_id": 1, "verdict": "pass", "expected_task_version": 1,
                                             "evidence": {"check": "passing"}},
    ("POST", "/api/agent/me/reviews/merge-close"): {"assignment_id": 1, "approval_id": 1},
    ("POST", "/api/agent/recovery/{task_id}/requeue"): {
        "actor_id": 1, "expected_task_version": 1, "expected_live_assignment_ids": [], "expected_running_run_ids": [],
        "expected_claim_generation": 1, "reason": "Fixture"},
    ("POST", "/api/agent/recovery/{task_id}/estimate"): {
        "expected_task_version": 1, "run_id": 1, "kind": "draft", "evidence_revision": "a" * 64,
        "remaining_hours": 1},
    ("POST", "/api/agent/recovery/{task_id}/release"): {
        "expected_task_version": 1, "expected_live_assignment_ids": [], "expected_running_run_ids": [],
        "expected_claim_generation": 1, "reason": "Fixture"},
    ("POST", "/api/agent/actors/{actor_id}/drain"): {"expected_queue_revision": 1, "reason": "Fixture"},
    ("POST", "/api/agent/projects/{project_id}/updates"): {"health": "on_track", "summary": "Fixture"},
    ("POST", "/api/agent/team-setup/apply"): {
        "manifest": EXAMPLE, "expected_topology_revision": 0, "plan_digest": "a" * 64, "approved_action_ids": ["action"]},
    ("POST", "/api/agent/team-setup/connection/apply"): {
        "topology_key": EXAMPLE["topology_key"], "expected_topology_revision": 0, "member": EXAMPLE["workers"][0],
        "plan_digest": "a" * 64, "confirmed_action_id": "action"},
    ("POST", "/api/agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change"): {
        "previous_instance_id": "rti-" + "1" * 32, "acknowledged_instance_id": None},
}


def url(path: str) -> str:
    text_parameters = {"actor_key", "preset_key", "key", "card_key"}
    filled = re.sub(r"\{(\w+)\}", lambda match: "fixture-name" if match[1] in text_parameters else "999999", path)
    if path.endswith(("reconcile", "reconcile-planning-window")):
        filled += "?apply=true"
    return filled


class Reached(Exception):
    """The reason has arrived where the route gives it to its command rules."""


@pytest.fixture
def recorded(monkeypatch):
    """Record the reason at the command context, or at the service for the routes that hand it on."""
    seen: list[str] = []

    def context(self, **data):
        seen.append(data["rationale"])
        raise Reached

    class Service:
        def __getattr__(self, name):
            async def method(*args, **kwargs):
                seen.append(kwargs["rationale"])
                raise Reached

            return method

    monkeypatch.setattr(AgentPlanningCommandContext, "__init__", context)
    monkeypatch.setitem(app.dependency_overrides, agent_router.get_agent_work_service, lambda: Service())
    return seen


def test_the_list_of_routes_is_the_application_s_own():
    assert len(ROUTES) >= 60
    assert set(BODIES) <= set(ROUTES)


@pytest.mark.parametrize("delivery_store", ["sqlite"], indirect=True)
@pytest.mark.parametrize(("method", "path"), ROUTES, ids=[f"{method} {path}" for method, path in ROUTES])
async def test_every_route_passes_the_decoded_reason_on(delivery_store, recorded, method, path):  # noqa: F811
    await _actors(delivery_store[0])
    async with client() as http:
        with pytest.raises(Reached):
            await http.request(method, url(path), headers=command("route", RUSSIAN), json=BODIES.get((method, path)))
    assert recorded == [RUSSIAN]


@pytest.mark.parametrize("delivery_store", ["sqlite"], indirect=True)
@pytest.mark.parametrize(("method", "path"), ROUTES, ids=[f"{method} {path}" for method, path in ROUTES])
async def test_access_is_checked_before_a_broken_encoding(delivery_store, monkeypatch, method, path):  # noqa: F811
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    get_settings.cache_clear()
    await _actors(delivery_store[0])
    broken = [("Idempotency-Key", "access"), ("X-Correlation-ID", "access"), (PLAIN, ""), (ENCODED, "%")]
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as anonymous:
            without_key = await anonymous.request(method, url(path), headers=broken, json=BODIES.get((method, path)))
            without_scope = await anonymous.request(method, url(path), headers=[*broken, ("X-Agent-API-Key", NO_SCOPE_KEY)],
                                                    json=BODIES.get((method, path)))
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()
    assert without_key.status_code == 401, without_key.text
    assert without_scope.status_code == 403, without_scope.text


QUALIFICATION_KEYS = "/api/agent/routing-qualification-keys"


async def _declare(http, key: str, headers):
    return await http.post(QUALIFICATION_KEYS, headers=headers, json={"key": key, "label": "Fixture skill"})


async def _reasons(factory, correlation: str) -> list[str]:
    """The reason as every record of one command holds it."""
    async with factory() as db:
        reasons = [json.loads(event.payload)["rationale"] for event in await db.scalars(
            select(TaskEvent).where(TaskEvent.correlation_id == correlation))]
        reasons += list(await db.scalars(select(RoutingQualificationKeyRevision.reason).where(
            RoutingQualificationKeyRevision.correlation_id == correlation)))
        reasons += [update.evidence_json["_agent_audit"]["rationale"] for update in await db.scalars(
            select(ProjectUpdateEntry).where(ProjectUpdateEntry.correlation_id == correlation))]
    return reasons


async def _written(factory) -> tuple[int, ...]:
    async with factory() as db:
        return tuple([await db.scalar(select(func.count()).select_from(table)) for table in (
            TaskEvent, AgentIdempotencyRecord, RoutingQualificationKey, AgentTeamApplyRun, AgentTaskAssignment)])


@pytest.mark.parametrize("reason", [
    "п", "я" * 2000, "水" * 2000, "🚀" * 2000,
    "two  spaces,\u00a0a no-break space, decomposed e\u0301 and \u0438\u0306, 👩\u200d👩\u200d👧 ❤\ufe0f, inside\ufeffthis and\u200fthat",
    "\u0301a leading combining mark",
    "Use the «small» model, “as agreed”, 'now' and \"today\"",
    "Checked вручную: модель v2, ок",
], ids=["one code point", "2000 Cyrillic", "2000 CJK", "2000 emoji", "as typed", "combining mark", "quotes", "mixed"])
async def test_a_reason_is_stored_as_sent(delivery_store, reason):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    async with client() as http:
        answer = await _declare(http, "fixture-skill", command("as-typed", reason))
    assert answer.status_code == 201, answer.text
    assert answer.json()["rationale"] == reason
    stored = await _reasons(factory, "as-typed")
    assert len(stored) == 2 and set(stored) == {reason}


@pytest.mark.parametrize("reason", ["п" * 2000, "🚀" * 2000, RUSSIAN], ids=["2000 Cyrillic", "2000 emoji", "Russian"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_a_team_apply_run_keeps_the_reason_whole(delivery_store, reason):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    async with factory() as db:
        await store_team(db, example_payload(), key="rationale-team")
    async with client() as http:
        points = await http.get("/api/agent/team-setup/starting-points", params={"topology_key": EXAMPLE["topology_key"]})
        assert points.status_code == 200, points.text
        body = await _apply_request(_Keyed(http), points.json())
        applied = await http.post("/api/agent/team-setup/apply", headers=command("apply", reason), json=body)
    assert applied.status_code == 200, applied.text
    async with factory() as db:
        assert list(await db.scalars(select(AgentTeamApplyRun.rationale).where(
            AgentTeamApplyRun.correlation_id == "apply"))) == [reason]


class _Keyed:
    """The replay helper signs with its own key; this one signs with the operator's."""

    def __init__(self, http) -> None:
        self.http = http

    async def get(self, path, *, headers, **kwargs):
        return await self.http.get(path, **kwargs)

    async def post(self, path, *, headers, **kwargs):
        return await self.http.post(path, **kwargs)


# --- Refusals ---------------------------------------------------------------------


@pytest.mark.parametrize("headers", [
    [(PLAIN, ""), (ENCODED, "0J8=")],
    [(PLAIN, ""), (ENCODED, b64(b"\xed\xa0\x80"))],
    [(PLAIN, "Checked"), (ENCODED, encoded(RUSSIAN))],
    [(PLAIN, "Checked"), (ENCODED, "")],
    [(PLAIN, ""), (PLAIN, "Checked"), (ENCODED, encoded(RUSSIAN))],
    [(PLAIN, ""), (ENCODED, encoded(RUSSIAN)), (ENCODED, encoded(RUSSIAN))],
], ids=["padding", "surrogate", "both", "empty beside plain", "a second plain header", "twice"])
async def test_a_header_that_cannot_be_used_is_refused_and_nothing_is_written(delivery_store, headers):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    before = await _written(factory)
    async with client() as http:
        answer = await _declare(http, "fixture-skill", [("Idempotency-Key", "broken"), ("X-Correlation-ID", "broken"), *headers])
    assert answer.status_code == 400, answer.text
    assert answer.json()["detail"]["code"] == "agent_rationale_malformed"
    assert set(answer.json()["detail"]) == {"code", "message"}
    assert await _written(factory) == before


@pytest.mark.parametrize("path", [
    "/api/agent/model-catalog/execution-provenance/999999/reconcile",
    "/api/agent/tasks/999999/reconcile-planning-window",
])
@pytest.mark.parametrize("apply", [False, True])
async def test_an_optional_route_refuses_the_new_header_alone(delivery_store, path, apply):  # noqa: F811
    await _actors(delivery_store[0])
    async with client() as http:
        answer = await http.post(path, params={"apply": apply}, headers={ENCODED: encoded(RUSSIAN)})
    assert answer.status_code == 400, answer.text
    assert answer.json()["detail"]["code"] == "agent_rationale_malformed"


@pytest.mark.parametrize("path", ["/api/agent/routing-qualification-keys", "/api/agent/assignments"])
async def test_a_required_route_answers_the_missing_header_as_before(delivery_store, path):  # noqa: F811
    await _actors(delivery_store[0])
    async with client() as http:
        answers = [await http.post(path, headers={"Idempotency-Key": "missing", "X-Correlation-ID": "missing", **extra},
                                   json={}) for extra in ({}, {ENCODED: encoded(RUSSIAN)}, {ENCODED: "%"})]
    assert {answer.status_code for answer in answers} == {422}
    assert len({answer.text for answer in answers}) == 1


FAMILIES: dict[str, tuple[str, dict[str, Any] | None]] = {
    "planning dependency": (QUALIFICATION_KEYS, {"key": "fixture-skill", "label": "Fixture skill"}),
    "team handler": ("/api/agent/team-setup/members/nobody/runtime-identity/acknowledge-change",
                     {"topology_key": "none-here", "previous_instance_id": "rti-" + "1" * 32, "acknowledged_instance_id": None}),
    "service command": ("/api/agent/projects/1/updates", {"health": "on_track", "summary": "Fixture"}),
    "optional header": ("/api/agent/model-catalog/execution-provenance/999999/reconcile", None),
}
UNSAFE = "Command metadata must not contain control characters or outer whitespace"


def _without_input(answer) -> str:
    """The answer with the quoted input removed, so that a plain and an encoded defect can be compared."""
    return re.sub(r"input_value=.*?, input_type=", "input_value=?, input_type=", answer.text)


@pytest.mark.parametrize("family", FAMILIES)
async def test_an_encoded_defect_is_refused_as_the_same_plain_defect(delivery_store, family):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    path, body = FAMILIES[family]
    before = await _written(factory)
    async with client() as http:
        async def send(headers):
            return await http.post(path, headers=headers, **({} if body is None else {"json": body}))

        empty_plain = await send(command("defect", plain=""))
        outer_plain = await send(command("defect", plain="a "))
        long_plain = await send(command("defect", plain="a" * 2001))
        pairs = [("", empty_plain, "String should have at least 1 character"), ("   ", outer_plain, UNSAFE),
                 (" a", outer_plain, UNSAFE), ("a ", outer_plain, UNSAFE),
                 ("a" * 2001, long_plain, "String should have at most 2000 characters")]
        for text, plain, message in pairs:
            answer = await send(command("defect", text))
            assert answer.status_code == plain.status_code, answer.text
            assert message in answer.text
            assert _without_input(answer) == _without_input(plain), text
        for control in ("a\x00b", "a\rb", "a\nb", "a\tb", "a\x7fb", "ok\r\nX-Injected: 1"):
            answer = await send(command("defect", control))
            assert answer.status_code == outer_plain.status_code, answer.text
            assert _without_input(answer) == _without_input(outer_plain), repr(control)
            assert "x-injected" not in {name.lower() for name in answer.headers}
        for character in ("\x85", "\u2028", "\u2029", "\u202e", "\u2066"):
            answer = await send(command("defect", f"a{character}b"))
            assert answer.status_code == 400 and answer.json()["detail"]["code"] == "agent_rationale_unprintable"
    assert await _written(factory) == before


@pytest.mark.parametrize("family", FAMILIES)
async def test_the_order_of_refusals_is_that_of_the_route_family(delivery_store, family):  # noqa: F811
    """A header defect comes before a wrong path value only in the planning dependency; the encoded form changes neither."""
    await _actors(delivery_store[0])
    path, body = FAMILIES[family]
    wrong = {"planning dependency": "/api/agent/planning/tasks/not-a-number/routing-assessment",
             "team handler": path,
             "service command": "/api/agent/recovery/not-a-number/requeue",
             "optional header": "/api/agent/model-catalog/execution-provenance/not-a-number/reconcile"}[family]
    sent = {} if family == "team handler" else {"json": {}}
    async with client() as http:
        plain = await http.post(wrong, headers=command("order", plain=""), **sent)
        same = await http.post(wrong, headers=command("order", ""), **sent)
        broken = await http.post(wrong, headers=[("Idempotency-Key", "order"), (PLAIN, ""), (ENCODED, "%")], **sent)
    assert (same.status_code, _without_input(same)) == (plain.status_code, _without_input(plain))
    assert plain.status_code == (400 if family == "planning dependency" else 422)
    # A decode refusal comes before every error of the route: its path, its other headers and its body.
    assert broken.status_code == 400 and broken.json()["detail"]["code"] == "agent_rationale_malformed"


# --- Repeats, both assessment and dispatch bodies, MCP and logs ------------------


@pytest.mark.parametrize("first_form", ["plain", "encoded"])
async def test_the_two_forms_of_one_text_are_one_command(delivery_store, first_form):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    text = "Checked by hand before the change"
    forms = {"plain": command("one-key", plain=text), "encoded": command("one-key", text)}
    async with client() as http:
        first = await _declare(http, "fixture-skill", forms[first_form])
        written = await _written(factory)
        second = await _declare(http, "fixture-skill", forms["encoded" if first_form == "plain" else "plain"])
    assert first.status_code == second.status_code == 201, second.text
    assert second.json() == first.json()
    assert await _written(factory) == written


async def test_a_command_recorded_before_the_change_replays_its_receipt(delivery_store):  # noqa: F811
    factory = delivery_store[0]
    recorded_receipt = json.loads((Path(__file__).with_name("fixtures") / "agent-rationale-replay.json")
                                  .read_text(encoding="utf-8"))["receipt"]
    # The replay fixture's operator was the third actor of a fresh database, as this one is.
    async with factory() as db:
        actor = AgentActor(name="replay-operator", display_name="Replay operator", role="pm", api_key_hash=hash_api_key(KEY),
                           scopes=json.dumps(["admin"]))
        db.add(actor)
        await db.flush()
        db.add(AgentIdempotencyRecord(actor_id=actor.id, **recorded_receipt["record"]))
        await db.commit()
    request = recorded_receipt["request"]
    written = await _written(factory)
    async with client() as http:
        for headers in (command(request["idempotency_key"], "Checked by hand before the change"),
                        command(request["idempotency_key"], plain="Checked by hand before the change")):
            answer = await http.post(QUALIFICATION_KEYS, headers=headers, json=request["body"])
            assert answer.status_code == recorded_receipt["answer"]["status"], answer.text
            assert json.loads(_normalized(answer.text)) == json.loads(recorded_receipt["answer"]["body"])
    assert await _written(factory) == written


async def _ready_task(factory, scenario) -> tuple[int, int]:
    """A task that can be assigned, and a worker that can take it."""
    async with factory() as db:
        db.add(AgentActor(name="rationale-worker", display_name="Rationale worker", role="worker",
                          api_key_hash=hash_api_key("rationale-worker-key"), scopes='["work:execute", "tasks:read"]',
                          quota_free_local=True))
        task = Task(title="Label the seed boxes", status="planned", priority=2, iteration_id=scenario.iterations[0],
                    project_id=scenario.projects[0], effort_days=1, effort_hours=8, tags='["agent", "cap:gardening"]')
        db.add(task)
        await db.commit()
        worker = await db.scalar(select(AgentActor.id).where(AgentActor.name == "rationale-worker"))
        return task.id, worker


@pytest.mark.parametrize("text", ["б" * 2001, "r" * 8000, "Order \u202ereversed\u202c here"],
                         ids=["2001 Cyrillic", "8000 letters", "bidirectional control"])
async def test_the_assessment_and_dispatch_bodies_keep_a_text_the_header_points_to(
        delivery_store, monkeypatch, text):  # noqa: F811
    """The page sends the sentence below in the header for such a text; the body field holds the text whole."""
    async def open_rollout(self, actor, **kwargs):
        return None

    monkeypatch.setattr(AgentRoutingService, "_require_preview_rollout", open_rollout)
    factory, scenario, _ = delivery_store
    await _actors(factory)
    task_id, worker_id = await _ready_task(factory, scenario)
    pointer = "See command payload rationale."
    async with client() as http:
        ready = await http.patch(f"/api/agent/planning/tasks/{task_id}", headers=command("brief", plain="Fixture"), json={
            "expected_version": 1, "brief": {
                "schema_version": 1, "goal": "Label the boxes", "context": "Fictional garden", "scope": "Labels only",
                "exclusions": "No new boxes", "verification": "Look at the boxes", "artifact_expectations": "A photograph",
                "acceptance_criteria": [{"text": "Each box has a label", "verification": "Look at the boxes"}]}})
        assert ready.status_code == 200, ready.text
        state = await http.get(f"/api/agent/planning/tasks/{task_id}/routing-assessment")
        assessment = await http.post(f"/api/agent/planning/tasks/{task_id}/routing-assessment",
                                     headers=command("assessment", plain=pointer), json={
            "expected_task_version": state.json()["current_task_version"], "band": "routine",
            "axes": {"reasoning": 1, "ambiguity": 1, "context_breadth": 1, "risk": 1, "verification_burden": 1},
            "required_skill_levels": {}, "required_model": {"minimum_reasoning_tier": 1, "minimum_context_tier": "small",
                                                           "modality_tags": ["text"], "tool_tags": [], "data_policy_tags": []},
            "review_mode": "standard", "confidence": 0.9, "reason_codes": [], "rationale": text})
        assert assessment.status_code == 201, assessment.text
        dispatch = await http.post("/api/agent/assignments", headers=command("dispatch", plain=pointer), json={
            "task_id": task_id, "actor_id": worker_id, "expected_task_version": state.json()["current_task_version"],
            "reason": text})
        assert dispatch.status_code == 201, dispatch.text
    async with factory() as db:
        assert (await db.scalar(select(TaskRoutingAssessment.rationale).where(TaskRoutingAssessment.task_id == task_id))) == text
        assert (await db.scalar(select(AgentTaskAssignment.reason).where(AgentTaskAssignment.task_id == task_id))) == text


@pytest.mark.parametrize("rationale", [RUSSIAN, "0J_RgNC40LzQtdGA"], ids=["Russian", "looks like base64url"])
async def test_an_mcp_rationale_is_stored_as_given(delivery_store, rationale):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _actors(factory)
    mcp_server.set_mcp_session_factory(factory)
    token = mcp_server._http_agent_key.set(KEY)
    try:
        await mcp_server.mcp.call_tool("agent_create_project_update", {
            "project_id": scenario.projects[0], "payload": {"health": "on_track", "summary": "Fixture"},
            "idempotency_key": "mcp", "rationale": rationale, "correlation_id": "mcp"})
    finally:
        mcp_server._http_agent_key.reset(token)
        mcp_server.reset_mcp_session_factory()
    assert set(await _reasons(factory, "mcp")) == {rationale}


async def test_no_reason_reaches_a_log(delivery_store, caplog):  # noqa: F811
    factory = delivery_store[0]
    await _actors(factory)
    assert not get_settings().debug
    caplog.set_level(logging.INFO)
    marker = "Маркер-причины-7Q"
    async with client() as http:
        assert (await _declare(http, "fixture-skill", command("log-1", marker))).status_code == 201
        assert (await _declare(http, "second-skill", command("log-2", plain="PLAINMARKER-7Q"))).status_code == 201
        for number, text in enumerate((f"{marker}\nforged line", f"{marker}\u202e", f" {marker}", marker * 200)):
            assert (await _declare(http, "third-skill", command(f"log-{number + 3}", text))).status_code == 400
        broken = [("Idempotency-Key", "log"), ("X-Correlation-ID", "log"), (PLAIN, ""), (ENCODED, encoded(marker) + "=")]
        assert (await _declare(http, "third-skill", broken)).status_code == 400
    lines = "\n".join(record.getMessage() for record in caplog.records)
    for secret in (marker, "PLAINMARKER-7Q", "forged line", encoded(marker), marker.encode("unicode_escape").decode()):
        assert secret not in lines


# --- What the page tells the empty-reason refusal by ------------------------------


def _marks_an_empty_reason(text: str) -> bool:
    lines = text.split("\n")
    if not lines[0].endswith(" for AgentPlanningCommandContext") or "rationale" not in lines:
        return False
    entry = lines[lines.index("rationale") + 1]
    return re.match(r" [^\[]*\[type=string_too_short,", entry) is not None


@pytest.mark.parametrize("family", FAMILIES)
async def test_an_empty_reason_is_answered_with_the_marks_the_page_looks_for(delivery_store, family):  # noqa: F811
    await _actors(delivery_store[0])
    path, body = FAMILIES[family]
    async with client() as http:
        answer = await http.post(path, headers=command("empty", plain=""), **({} if body is None else {"json": body}))
    detail = answer.json()["detail"]
    text = detail if isinstance(detail, str) else detail["message"]
    assert _marks_an_empty_reason(text), text
    # The page's own tests read the same text from their fixture.
    fixture = json.loads(UI_FIXTURE.read_text(encoding="utf-8"))["emptyReason"]
    assert _marks_an_empty_reason(fixture)
    assert text.split("\n")[0] == fixture.split("\n")[0]
