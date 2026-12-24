"""Team writes publish the revision header they read, and behave as published.

``OPERATIONS`` classifies every write of the team routes. A write that the
application gains without an entry fails ``test_every_team_write_is_classified``,
and the probe then sends the new entry a wrong context, so an entry cannot claim
that a write ignores the header while it reads it.
"""

from __future__ import annotations

import json
import re
import runpy
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import select, update

from app.config import get_settings
from app.main import app
from app.models.calendar import Calendar
from app.models.project import Project
from app.models.iteration import Iteration
from app.models.task import Task
from app.models.agent import AgentActor, AgentTaskAssignment, TaskEvent
from app.models.team_member import (
    TeamMember, TeamMemberCapacityAdjustment, TeamMemberProfile, TeamMemberProfileSkill, Vacation,
)
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import managed_store  # noqa: F401

HEADER = "X-Expected-Revisions"
ROOT = Path(__file__).resolve().parents[2]
SECOND_MONDAY, SECOND_FRIDAY = "2027-01-11", "2027-01-15"
CLEANUP_URL = "/api/team-directory/cleanup"
TRANSITION_URL = "/api/operating-teams/transition"


@dataclass(frozen=True)
class Write:
    """How one team write treats the observed planning context."""

    context: str
    """``header_or_body``, ``header``, ``preview``, ``merge``, ``transition``, ``cleanup`` or ``none``."""

    @property
    def reads_header(self) -> bool:
        return self.context != "none"


OPERATIONS: dict[tuple[str, str], Write] = {
    ("POST", "/api/operating-teams"): Write("none"),
    ("PATCH", "/api/operating-teams/{team_id}"): Write("none"),
    ("POST", "/api/operating-teams/transition"): Write("transition"),
    ("POST", "/api/team-directory/cleanup"): Write("cleanup"),
    ("POST", "/api/team-directory/agents/{actor_id}/deletion"): Write("none"),
    ("POST", "/api/team-directory/agents/{actor_id}/archive"): Write("none"),
    ("POST", "/api/team-directory/model-cleanup"): Write("none"),
    ("POST", "/api/team-directory/binding-cleanup"): Write("none"),
    ("POST", "/api/team-member-profiles"): Write("none"),
    ("PUT", "/api/team-member-profiles/{profile_id}"): Write("header_or_body"),
    ("POST", "/api/team-member-profiles/{profile_id}/seed-key"): Write("none"),
    ("POST", "/api/team-member-profiles/{profile_id}/merge"): Write("merge"),
    ("DELETE", "/api/team-member-profiles/{profile_id}"): Write("header"),
    ("POST", "/api/team-member-profiles/{profile_id}/skills"): Write("header_or_body"),
    ("PUT", "/api/team-member-profiles/{profile_id}/skills/{skill_id}"): Write("header_or_body"),
    ("DELETE", "/api/team-member-profiles/{profile_id}/skills/{skill_id}"): Write("header"),
    ("POST", "/api/iterations/{iteration_id}/team"): Write("header_or_body"),
    ("PUT", "/api/team-members/{member_id}"): Write("header_or_body"),
    ("DELETE", "/api/team-members/{member_id}"): Write("header"),
    ("POST", "/api/team-members/{member_id}/capacity-adjustments/preview"): Write("preview"),
    ("POST", "/api/team-members/{member_id}/capacity-adjustments"): Write("header_or_body"),
    ("POST", "/api/team-capacity-transfers/preview"): Write("preview"),
    ("POST", "/api/team-capacity-transfers"): Write("header_or_body"),
    ("POST", "/api/team-capacity-transfers/{group_token}/withdraw/preview"): Write("preview"),
    ("POST", "/api/team-capacity-transfers/{group_token}/withdraw"): Write("header_or_body"),
    ("POST", "/api/team-members/{member_id}/vacations"): Write("header_or_body"),
    ("DELETE", "/api/vacations/{vacation_id}"): Write("header"),
    ("POST", "/api/iterations/{iteration_id}/team/vacations/import"): Write("header"),
    ("POST", "/api/iterations/{iteration_id}/team/import"): Write("header_or_body"),
}
READERS = sorted(key for key, write in OPERATIONS.items() if write.reads_header)
PREVIEWS = sorted(key for key, write in OPERATIONS.items() if write.context == "preview")
WITH_BODY_CONTEXT = sorted(key for key, write in OPERATIONS.items()
                           if write.context in {"header_or_body", "preview"})


def name(key: tuple[str, str]) -> str:
    return f"{key[0]} {key[1].removeprefix('/api')}"


def team_operations() -> dict[tuple[str, str], dict[str, Any]]:
    """Every operation the application publishes for the team routes, reads included."""
    return {(method.upper(), path): operation
            for path, item in app.openapi()["paths"].items()
            for method, operation in item.items()
            if "Team" in operation.get("tags", [])}


def revision_header(operation: dict[str, Any]) -> dict[str, Any] | None:
    found = [p for p in operation.get("parameters", []) if p["in"] == "header" and p["name"] == HEADER]
    assert len(found) <= 1
    return found[0] if found else None


def body_fields(operation: dict[str, Any], schema: dict[str, Any]) -> set[str]:
    content = operation.get("requestBody", {}).get("content", {}).get("application/json")
    if not content or "$ref" not in content["schema"]:
        return set()
    return set(schema["components"]["schemas"][content["schema"]["$ref"].rsplit("/", 1)[-1]]["properties"])


ANNOUNCEMENTS = {
    "such an object is refused with ": "malformed",
    "the change affects (else ": "other_iterations",
    "must name exactly (else ": "other_iterations",
    "at their current revisions (else ": "stale",
    "compared iteration is refused with ": "stale",
    "needs the same revision (else ": "conflict",
    "refuses the write with ": "missing",
    "entries set a team with ": "missing",
    "has no row in, is refused with ": "checked",
}
ANNOUNCED = {
    "header_or_body": {"malformed", "other_iterations", "stale", "conflict", "missing"},
    "header": {"malformed", "other_iterations", "stale", "missing"},
    "preview": {"malformed", "other_iterations", "stale", "conflict"},
    "merge": {"malformed", "conflict"},
    "transition": {"malformed", "other_iterations", "stale", "missing"},
    "cleanup": {"malformed", "checked"},
}


def announced(description: str) -> dict[str, tuple[int, str | None]]:
    """The refusals a description announces, as (status, code or None) by what provokes them."""
    found, codes = {}, []
    for match in re.finditer(r"(?:with|else) (\d{3})(?: ([a-z]+(?:_[a-z]+)+))?", description):
        lead = description[:match.start(1)]
        situations = [situation for words, situation in ANNOUNCEMENTS.items() if lead.endswith(words)]
        assert len(situations) == 1, f"No test provokes: ...{lead[-90:]}{match[0]}"
        found[situations[0]] = (int(match[1]), match[2])
        codes.append(match[2])
    named = re.findall(r"[a-z]+(?:_[a-z]+)+", description)
    assert sorted(word for word in named if word != "expected_revisions") == sorted(filter(None, codes))
    return found


# --- what the application publishes ---------------------------------------------------------


def test_every_team_write_is_classified():
    published = {key for key in team_operations() if key[0] != "GET"}
    assert published - set(OPERATIONS) == set(), "Classify the new team write in OPERATIONS"
    assert set(OPERATIONS) - published == set(), "A classified team write is no longer published"


def test_exactly_the_writes_that_read_the_header_declare_it():
    declared = {key: header for key, operation in team_operations().items()
                if (header := revision_header(operation)) is not None}
    assert set(declared) == set(READERS)
    for key, header in declared.items():
        assert header.get("required", False) is False, key
        assert "invalid_revision_context" in header["description"], key


@pytest.mark.parametrize("key", READERS, ids=name)
def test_declared_inputs_name_where_the_context_goes(key):
    schema = app.openapi()
    operation = team_operations()[key]
    description = revision_header(operation)["description"]
    context = OPERATIONS[key].context
    takes_body_context = "expected_revisions" in body_fields(operation, schema)
    assert takes_body_context == (context in {"header_or_body", "preview", "merge"}), key
    said = {
        "header_or_body": ("body field expected_revisions carries the same context", "With neither"),
        "header": ("from this header only", "Without it"),
        "preview": ("never requires a context",),
        "merge": ("carries the context", "does not replace it"),
        "transition": ("from this header only", "A dry run compares a header the same way"),
        "cleanup": ("Leave it out", "body field revision"),
    }[context]
    assert [phrase for phrase in said if phrase not in description] == [], key


def test_admin_contract_publishes_every_reader():
    exporter = runpy.run_path(str(ROOT / "scripts/generate_client_contract.py"))
    contract = exporter["build_contract"]("admin")
    missing = [name(key) for key in READERS
               if revision_header(contract["paths"].get(key[1], {}).get(key[0].lower(), {})) is None]
    assert missing == []


# --- what the application does --------------------------------------------------------------


@dataclass
class World:
    """One seeded workspace and the requests that each team write can succeed with."""

    client: httpx.AsyncClient
    factory: Any
    iterations: tuple[int, int, int]
    ids: dict[str, Any]

    async def revisions(self, scope) -> dict[str, int]:
        async with self.factory() as db:
            rows = await db.execute(select(Iteration.id, Iteration.revision).where(Iteration.id.in_(scope)))
            return {str(key): value for key, value in rows.all()}

    async def peer_change(self, scope) -> None:
        async with self.factory() as db:
            await db.execute(update(Iteration).where(Iteration.id.in_(scope))
                             .values(revision=Iteration.revision + 1))
            await db.commit()

    async def call(self, request: "Request", *, header=None, body_context=None):
        headers = {} if header is None else {HEADER: header if isinstance(header, str) else json.dumps(header)}
        body = request.body
        if body_context is not None:
            body = {**(body or {}), "expected_revisions": body_context}
        return await self.client.request(request.method, request.url, json=body, headers=headers)


@dataclass
class Request:
    method: str
    url: str
    body: dict | None
    scope: tuple[int, ...]
    """The iterations the write observes."""


@pytest_asyncio.fixture
async def world(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    first, second = scenario.iterations
    member, sibling = scenario.capacity_rows
    async with factory() as db:
        # Dated capacity commands refuse dates that have passed, so the scenario moves ahead.
        calendar_id = (await db.get(Iteration, first)).calendar_id
        await db.execute(update(Calendar).where(Calendar.id == calendar_id).values(year=2027))
        await db.execute(update(Iteration).values(start_date=date(2027, 1, 4), end_date=date(2027, 1, 29)))
        # A transfer needs room on the row that receives capacity.
        await db.execute(update(TeamMember).where(TeamMember.id == sibling).values(availability_percent=50))
        third = Iteration(name="Cleanup delivery", start_date=date(2027, 1, 4), end_date=date(2027, 1, 29),
                          calendar_id=calendar_id, project_id=scenario.projects[1])
        duplicate = TeamMemberProfile(display_name="Duplicate person", profile_kind="human",
                                      automation_enabled=False)
        automation = TeamMemberProfile(display_name="Automation profile", profile_kind="agent")
        unkeyed = TeamMemberProfile(display_name="Unkeyed person", profile_kind="human")
        db.add_all([third, duplicate, automation, unkeyed])
        await db.flush()
        db.add_all([
            TeamMember(iteration_id=third.id, name=duplicate.display_name, position="Engineer",
                       profile_id=duplicate.id),
            TeamMember(iteration_id=third.id, name=automation.display_name, position="Agent",
                       profile_id=automation.id),
        ])
        skill = TeamMemberProfileSkill(profile_id=scenario.profile, skill_key="seeded", skill_name="Seeded")
        vacation = Vacation(team_member_id=member, start_date=date(2027, 1, 25), end_date=date(2027, 1, 26))
        removable = AgentActor(name="removable", display_name="Removable", role="worker",
                               api_key_hash="r" * 64, scopes="[]", enabled=False, lifecycle_state="disabled")
        archivable = AgentActor(name="archivable", display_name="Archivable", role="worker",
                                api_key_hash="a" * 64, scopes="[]", enabled=False, lifecycle_state="disabled")
        db.add_all([skill, vacation, removable, archivable])
        await db.flush()
        db.add(TaskEvent(task_id=scenario.tasks["planned"], actor_type="agent", actor_id=archivable.id,
                         event_type="agent.checkpoint", payload="{}"))
        await db.commit()
        ids = {"profile": scenario.profile, "duplicate": duplicate.id, "unkeyed": unkeyed.id,
               "member": member, "sibling": sibling, "skill": skill.id, "vacation": vacation.id,
               "removable": removable.id, "archivable": archivable.id, "project": scenario.projects[0]}
        iterations = (first, second, third.id)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                                 headers={"X-Admin-API-Key": "managed-operator-fixture"}) as client:
        yield World(client, factory, iterations, ids)


@asynccontextmanager
async def strict_versions(monkeypatch):
    monkeypatch.setenv("STRICT_MUTATION_VERSIONS", "true")
    get_settings.cache_clear()
    try:
        yield
    finally:
        monkeypatch.delenv("STRICT_MUTATION_VERSIONS")
        get_settings.cache_clear()


async def ok(response) -> Any:
    assert response.status_code in {200, 201}, response.text
    return response.json()


async def build(world: World, key: tuple[str, str]) -> Request:
    """A request for ``key`` that succeeds when its context is right, with any setup it needs."""
    first, second, third = world.iterations
    ids, client = world.ids, world.client
    person = (first, second)
    profile = f"/api/team-member-profiles/{ids['profile']}"
    row = f"/api/team-members/{ids['member']}"
    adjustment = {"adjustments": [{"start_date": SECOND_MONDAY, "end_date": SECOND_FRIDAY,
                                   "availability_percent": 50}], "reason": "Part time"}
    transfer = {"target_member_id": ids["sibling"], "sources": [{"member_id": ids["member"], "transferred_percent": 10}],
                "start_date": SECOND_MONDAY, "end_date": SECOND_FRIDAY, "reason": "Help the other team"}
    method, template = key

    def request(url, body=None, scope=person):
        return Request(method, url, body, tuple(scope))

    async def applied_transfer() -> str:
        result = await ok(await client.post("/api/team-capacity-transfers", json=transfer))
        return result["group_token"]

    async def reviewed(url) -> dict:
        return {"revision": (await ok(await client.get(url)))["revision"]}

    match (method, template.removeprefix("/api")):
        case ("POST", "/operating-teams"):
            return request("/api/operating-teams", {"name": "New team"}, ())
        case ("PATCH", "/operating-teams/{team_id}"):
            team = await ok(await client.post("/api/operating-teams", json={"name": "Team"}))
            return request(f"/api/operating-teams/{team['id']}",
                           {"expected_version": team["version"], "name": "Renamed team"}, ())
        case ("POST", "/operating-teams/transition"):
            team = await ok(await client.post("/api/operating-teams", json={
                "name": "Delivery", "members": [{"kind": "person", "id": ids["profile"]}]}))
            mapping = {"projects": {str(ids["project"]): team["id"]}, "dry_run": True}
            preview = await ok(await client.post("/api/operating-teams/transition", json=mapping))
            return request("/api/operating-teams/transition",
                           {**mapping, "dry_run": False, "expected_digest": preview["digest"]}, (first,))
        case ("POST", "/team-directory/cleanup"):
            return request("/api/team-directory/cleanup",
                           await reviewed("/api/team-directory/cleanup"), (third,))
        case ("POST", "/team-directory/agents/{actor_id}/deletion"):
            url = f"/api/team-directory/agents/{ids['removable']}/deletion"
            return request(url, await reviewed(url), ())
        case ("POST", "/team-directory/agents/{actor_id}/archive"):
            url = f"/api/team-directory/agents/{ids['archivable']}"
            return request(f"{url}/archive", await reviewed(f"{url}/deletion"), ())
        case ("POST", "/team-directory/model-cleanup" | "/team-directory/binding-cleanup"):
            return request(template, await reviewed(template), ())
        case ("POST", "/team-member-profiles"):
            return request("/api/team-member-profiles", {"display_name": "Another person"}, ())
        case ("PUT", "/team-member-profiles/{profile_id}"):
            return request(profile, {"headline": "Builder"})
        case ("POST", "/team-member-profiles/{profile_id}/seed-key"):
            return request(f"/api/team-member-profiles/{ids['unkeyed']}/seed-key", {"seed_key": "unkeyed"}, ())
        case ("POST", "/team-member-profiles/{profile_id}/merge"):
            preview = await ok(await client.get(f"{profile}/merge-preview",
                                                params={"source_profile_id": ids["duplicate"]}))
            assert preview["can_apply"], preview["conflicts"]
            return request(f"{profile}/merge",
                           {"source_profile_id": ids["duplicate"], "preview_digest": preview["preview_digest"],
                            "expected_revisions": preview["expected_revisions"], "reason": "Same person"},
                           map(int, preview["expected_revisions"]))
        case ("DELETE", "/team-member-profiles/{profile_id}"):
            return request(profile)
        case ("POST", "/team-member-profiles/{profile_id}/skills"):
            return request(f"{profile}/skills", {"skill_key": "added", "skill_name": "Added"})
        case ("PUT", "/team-member-profiles/{profile_id}/skills/{skill_id}"):
            return request(f"{profile}/skills/{ids['skill']}", {"level": 5})
        case ("DELETE", "/team-member-profiles/{profile_id}/skills/{skill_id}"):
            return request(f"{profile}/skills/{ids['skill']}")
        case ("POST", "/iterations/{iteration_id}/team"):
            return request(f"/api/iterations/{first}/team",
                           {"name": "New person", "position": "Developer"}, (first,))
        case ("PUT", "/team-members/{member_id}"):
            return request(row, {"availability_percent": 90})
        case ("DELETE", "/team-members/{member_id}"):
            return request(row)
        case ("POST", "/team-members/{member_id}/capacity-adjustments/preview"):
            return request(f"{row}/capacity-adjustments/preview", adjustment)
        case ("POST", "/team-members/{member_id}/capacity-adjustments"):
            return request(f"{row}/capacity-adjustments", adjustment)
        case ("POST", "/team-capacity-transfers/preview"):
            return request("/api/team-capacity-transfers/preview", transfer)
        case ("POST", "/team-capacity-transfers"):
            return request("/api/team-capacity-transfers", transfer)
        case ("POST", "/team-capacity-transfers/{group_token}/withdraw/preview"):
            return request(f"/api/team-capacity-transfers/{await applied_transfer()}/withdraw/preview",
                           {"reason": "Return it"})
        case ("POST", "/team-capacity-transfers/{group_token}/withdraw"):
            return request(f"/api/team-capacity-transfers/{await applied_transfer()}/withdraw",
                           {"reason": "Return it"})
        case ("POST", "/team-members/{member_id}/vacations"):
            return request(f"{row}/vacations", {"start_date": "2027-01-18", "end_date": "2027-01-19"})
        case ("DELETE", "/vacations/{vacation_id}"):
            return request(f"/api/vacations/{ids['vacation']}")
        case ("POST", "/iterations/{iteration_id}/team/vacations/import"):
            csv_text = f"member_id,start_date,end_date\n{ids['member']},2027-01-18,2027-01-19"
            return request(f"/api/iterations/{first}/team/vacations/import", {"csv_text": csv_text})
        case ("POST", "/iterations/{iteration_id}/team/import"):
            return request(f"/api/iterations/{first}/team/import",
                           {"text": '-- "Imported person" Developer 100 1.0 20'}, (first,))
    raise AssertionError(f"Give {name(key)} a request that succeeds")


def refused(response, status: int, code: str) -> None:
    assert response.status_code == status, response.text
    assert response.json()["detail"]["code"] == code, response.text


@pytest.mark.parametrize("key", sorted(OPERATIONS), ids=name)
async def test_a_wrong_header_is_refused_only_where_it_is_declared(world, key):
    request = await build(world, key)
    wrong = {iteration: revision + 7 for iteration, revision in
             (await world.revisions(request.scope or world.iterations)).items()}
    response = await world.call(request, header=wrong)
    if OPERATIONS[key].reads_header:
        assert response.status_code == 409, response.text
        await ok(await world.call(request, header=await world.revisions(request.scope)))
    else:
        await ok(response)


@pytest.mark.parametrize("key", READERS, ids=name)
async def test_malformed_and_stale_headers_change_nothing(world, key):
    request = await build(world, key)
    context = OPERATIONS[key].context
    observed = await world.revisions(request.scope)
    too_many = json.dumps({str(iteration): 1 for iteration in range(1, 502)})
    too_long = '{"1":' + " " * 16_384 + "1}"
    nested = "[" * 8_000 + "]" * 8_000
    for malformed in ("", "not json", "[]", "1", '"a"', "null", nested, '{"x": 1}', '{"1": 0}', '{"1": 1.5}',
                      '{"1": "1"}', '{"1": true}', too_many, too_long):
        refused(await world.call(request, header=malformed), 422, "invalid_revision_context")

    await world.peer_change(request.scope)
    current = await world.revisions(request.scope)
    if context == "cleanup":
        # Its body names the observed state too, which is refused before the header is compared.
        refused(await world.call(request, header=observed), 409, "team_cleanup_stale")
        request = await build(world, key)
    refused(await world.call(request, header=observed), 409,
            "conflicting_revision_context" if context == "cleanup" else "iteration_version_conflict")

    if context != "merge":
        # A context that names another set of iterations than the write affects.
        refused(await world.call(request, header={**current, "999999": 1}), 409, "planning_scope_changed")
    assert await world.revisions(request.scope) == current
    if context == "cleanup":
        # Its own observed state already names every iteration, so an empty header is accepted.
        await ok(await world.call(request, header={}))
    elif context != "merge":
        refused(await world.call(request, header={}), 409, "planning_scope_changed")
        assert await world.revisions(request.scope) == current


@pytest.mark.parametrize("key", READERS, ids=name)
async def test_a_missing_context_is_accepted_until_observed_revisions_are_required(world, monkeypatch, key):
    request = await build(world, key)
    context = OPERATIONS[key].context
    async with strict_versions(monkeypatch):
        response = await world.call(request)
        if context in {"preview", "cleanup", "merge"}:
            # A preview needs no context; a cleanup and a merge carry theirs in the body.
            await ok(response)
            return
        refused(response, 422, "mutation_revision_required")
    # The same request from a client that never sent a context.
    await ok(await world.call(request))


async def hold_work(world: World, *, profile_id: int | None = None, titles=("Planned", "Harbor leaf")) -> None:
    """Give one agent a live claim and an accepted assignment on the named tasks."""
    async with world.factory() as db:
        actor = AgentActor(name="holder", display_name="Holder", role="worker", api_key_hash="h" * 64,
                           scopes="[]", profile_id=profile_id)
        db.add(actor)
        await db.flush()
        for number, task in enumerate(await db.scalars(select(Task).where(Task.title.in_(titles)))):
            task.claimed_by, task.claim_id, task.claim_generation = actor.id, str(number) * 32, 1
            task.claim_expires_at = utc_now() + timedelta(hours=1)
            db.add(AgentTaskAssignment(task_id=task.id, actor_id=actor.id, purpose="execution", state="accepted",
                                       queue_class="normal", queue_rank=1 + number, task_version=task.version,
                                       assigned_by_actor_id=actor.id))
        await db.commit()


@pytest.mark.parametrize("held", [False, True], ids=["free", "work-held"])
@pytest.mark.parametrize("key", READERS, ids=name)
async def test_each_announced_refusal_is_the_one_the_server_gives(world, monkeypatch, key, held):
    context = OPERATIONS[key].context
    promised = announced(revision_header(team_operations()[key])["description"])
    assert set(promised) == ANNOUNCED[context]
    # A cleanup reviews held work, so it must exist before the review; a transfer refuses it, so after.
    if held and context == "cleanup":
        await hold_work(world)
    request = await build(world, key)
    if held and context != "cleanup":
        await hold_work(world)

    async def refuses(situation, **sent):
        status, code = promised[situation]
        response = await world.call(request, **sent)
        assert response.status_code == status, f"{situation}: {response.text}"
        if code is not None:
            assert response.json()["detail"]["code"] == code, f"{situation}: {response.text}"

    observed = await world.revisions(request.scope)
    other = {iteration: revision + 1 for iteration, revision in observed.items()}
    await refuses("malformed", header="[]")
    if "conflict" in promised:
        await refuses("conflict", header=observed, body_context=other)
    if "missing" in promised:
        async with strict_versions(monkeypatch):
            await refuses("missing")
    if "other_iterations" in promised:
        await refuses("other_iterations", header={**observed, "999999": 1})
    if "checked" in promised:
        await refuses("checked", header=other)
        await refuses("checked", header={**observed, "999999": 1})
    if "stale" in promised:
        await world.peer_change(request.scope)
        await refuses("stale", header=observed)


async def test_the_header_limits(world):
    request = await build(world, ("PUT", "/api/team-member-profiles/{profile_id}"))
    most_entries = {str(iteration): 1 for iteration in range(1, 501)}
    longest = '{"1":' + " " * (16_384 - 7) + "1}"
    assert len(longest) == 16_384
    for accepted in ('{"4": 2, "9": 1}', most_entries, longest):
        refused(await world.call(request, header=accepted), 409, "planning_scope_changed")
    # One character or one entry more is refused, although the map is as well formed as before.
    one_more_character = longest.replace("1}", " 1}")
    assert len(one_more_character) == 16_385 and json.loads(one_more_character) == {"1": 1}
    for too_large in ({**most_entries, "501": 1}, one_more_character):
        refused(await world.call(request, header=too_large), 422, "invalid_revision_context")


@pytest.mark.parametrize("key", PREVIEWS, ids=name)
async def test_a_preview_changes_nothing_and_needs_no_context(world, monkeypatch, key):
    request = await build(world, key)
    columns = (TeamMemberCapacityAdjustment.id, TeamMemberCapacityAdjustment.withdrawn_at)

    async def state():
        async with world.factory() as db:
            rows = (await db.execute(select(*columns).order_by(columns[0]))).all()
        return await world.revisions(world.iterations), rows

    before = await state()
    async with strict_versions(monkeypatch):
        await ok(await world.call(request))
    await ok(await world.call(request, header=await world.revisions(request.scope)))
    assert await state() == before


# --- the cleanup ----------------------------------------------------------------------------


async def cleanup_of(world: World, *, held: bool = False, second_profile: bool = False,
                     remove_profiles: bool = True) -> Request:
    """A reviewed cleanup of one agent profile with rows in two iterations."""
    _, second, third = world.iterations
    async with world.factory() as db:
        profile = await db.scalar(select(TeamMemberProfile).where(
            TeamMemberProfile.display_name == "Automation profile"))
        db.add(TeamMember(iteration_id=second, name=profile.display_name, position="Agent", profile_id=profile.id))
        if second_profile:
            other = TeamMemberProfile(display_name="Other automation", profile_kind="agent")
            db.add(other)
            await db.flush()
            db.add(TeamMember(iteration_id=third, name=other.display_name, position="Agent", profile_id=other.id))
        if not remove_profiles:
            profile.profile_kind = "human"
        await db.commit()
        profile_id = profile.id
    if held:
        await hold_work(world, profile_id=profile_id, titles=("Harbor leaf",))
    preview = await ok(await world.client.get(CLEANUP_URL))
    assert preview["profiles"] == (0 if not remove_profiles else 2 if second_profile else 1)
    return Request("POST", CLEANUP_URL, {"revision": preview["revision"]}, (second, third))


@pytest.mark.parametrize("held", [False, True], ids=["free", "work-held"])
@pytest.mark.parametrize("named", ["no header", "{}", "second only", "third only", "both"])
async def test_a_cleanup_header_need_not_be_complete(world, monkeypatch, held, named):
    request = await cleanup_of(world, held=held)
    current = await world.revisions(request.scope)
    second, third = (str(iteration) for iteration in request.scope)
    header = {"no header": None, "{}": {}, "second only": {second: current[second]},
              "third only": {third: current[third]}, "both": current}[named]
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, header=header))


@pytest.mark.parametrize("held", [False, True], ids=["free", "work-held"])
async def test_a_cleanup_refuses_a_wrong_revision_or_an_iteration_outside_the_profile(world, held):
    request = await cleanup_of(world, held=held)
    current = await world.revisions(request.scope)
    second, third = (str(iteration) for iteration in request.scope)
    first = str(world.iterations[0])
    refused(await world.call(request, header={**current, first: 1}), 409, "planning_scope_changed")
    # Draining held work locks its iteration against the header before any profile is compared,
    # so the code depends on it; the description therefore names none.
    refused(await world.call(request, header={second: current[second] + 7}), 409,
            "iteration_version_conflict" if held else "conflicting_revision_context")
    refused(await world.call(request, header={third: current[third] + 7}), 409, "conflicting_revision_context")
    assert await world.revisions(request.scope) == current
    # The header does not replace the reviewed state in the body.
    stale = Request(request.method, request.url, {"revision": "0" * 64}, request.scope)
    refused(await world.call(stale, header=current), 409, "team_cleanup_stale")
    await ok(await world.call(request, header=current))


@pytest.mark.parametrize("held", [False, True], ids=["free", "work-held"])
@pytest.mark.parametrize("accepted", ["{}", "third only"])
async def test_a_cleanup_compares_the_header_with_each_removed_profile(world, held, accepted):
    request = await cleanup_of(world, held=held, second_profile=True)
    current = await world.revisions(request.scope)
    second, third = (str(iteration) for iteration in request.scope)
    # The other profile has no row in the second iteration.
    refused(await world.call(request, header=current), 409, "planning_scope_changed")
    refused(await world.call(request, header={second: current[second]}), 409, "planning_scope_changed")
    await ok(await world.call(request, header={} if accepted == "{}" else {third: current[third]}))


async def test_a_cleanup_that_removes_no_profile_compares_none(world):
    request = await cleanup_of(world, remove_profiles=False)
    await ok(await world.call(request, header={str(world.iterations[0]): 999, "999999": 1}))


# --- the transition -------------------------------------------------------------------------


async def operating_team(world: World, *people: str) -> int:
    members = [{"kind": "person", "id": world.ids[person]} for person in people or ("profile",)]
    return (await ok(await world.client.post("/api/operating-teams",
                                             json={"name": "Delivery", "members": members})))["id"]


async def reviewed_mapping(world: World, mapping: dict, scope) -> Request:
    preview = await ok(await world.client.post(TRANSITION_URL, json=mapping))
    return Request("POST", TRANSITION_URL, {**mapping, "dry_run": False, "expected_digest": preview["digest"]},
                   tuple(scope))


async def test_a_mapped_project_needs_every_one_of_its_iterations(world):
    first, second, _ = world.iterations
    async with world.factory() as db:
        db.add(Task(title="Second period leaf", iteration_id=second, project_id=world.ids["project"]))
        await db.commit()
    team = await operating_team(world)
    request = await reviewed_mapping(world, {"projects": {str(world.ids["project"]): team}}, (first, second))
    observed = await world.revisions(request.scope)
    refused(await world.call(request, header={str(first): observed[str(first)]}), 409, "planning_scope_changed")
    await ok(await world.call(request, header=observed))


async def test_a_dry_run_compares_a_header_the_same_way(world, monkeypatch):
    first, _, _ = world.iterations
    team = await operating_team(world)
    request = Request("POST", TRANSITION_URL, {"projects": {str(world.ids["project"]): team}}, (first,))
    observed = await world.revisions(request.scope)
    wrong = {iteration: revision + 7 for iteration, revision in observed.items()}
    refused(await world.call(request, header=wrong), 409, "iteration_version_conflict")
    refused(await world.call(request, header={**observed, "999999": 1}), 409, "planning_scope_changed")
    async with strict_versions(monkeypatch):
        await ok(await world.call(request))
        await ok(await world.call(request, header=observed))
    assert await world.revisions(request.scope) == observed


@pytest.mark.parametrize("named", [True, False], ids=["iteration named", "iteration left out"])
async def test_a_linked_capacity_row_compares_the_revision_the_header_names(world, monkeypatch, named):
    first, second, _ = world.iterations
    async with world.factory() as db:
        unlinked = TeamMember(iteration_id=first, name="Unlinked row", position="Engineer")
        db.add(unlinked)
        await db.commit()
    team = await operating_team(world, "profile", "unkeyed")
    # The row's project needs its team before the row can be mapped to one of the members.
    await ok(await world.call(await reviewed_mapping(world, {"projects": {str(world.ids["project"]): team}}, ())))
    mapping = {"allocations": {str(unlinked.id): {"kind": "person", "id": world.ids["unkeyed"]}}}
    request = await reviewed_mapping(world, mapping, (first,))
    observed = await world.revisions(request.scope)
    stale = {iteration: revision + 1 for iteration, revision in observed.items()}
    refused(await world.call(request, header=stale), 409, "iteration_version_conflict")
    dry_run = Request(request.method, request.url, mapping, request.scope)
    refused(await world.call(dry_run, header=stale), 409, "iteration_version_conflict")
    header = observed if named else await world.revisions((second,))
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, header=header))


async def test_an_initiative_entry_does_not_use_the_header(world, monkeypatch):
    initiative = await ok(await world.client.post("/api/initiatives", json={"name": "Initiative"}))
    async with world.factory() as db:
        await db.execute(update(Project).where(Project.id == world.ids["project"])
                         .values(initiative_id=initiative["id"]))
        await db.commit()
    team = await operating_team(world)
    request = await reviewed_mapping(world, {"initiatives": {str(initiative["id"]): team}}, ())
    wrong = {str(iteration): 999 for iteration in world.iterations}
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, header=wrong))
    project = await ok(await world.client.get(f"/api/projects/{world.ids['project']}"))
    assert (project["effective_team_id"], project["effective_team_source"]) == (team, "initiative")


async def test_a_transition_takes_no_body_context(world):
    response = await world.client.post(TRANSITION_URL, json={"expected_revisions": {}, "projects": {}})
    assert response.status_code == 422, response.text
    assert response.json()["detail"][0]["loc"][-1] == "expected_revisions"


# --- the merge ------------------------------------------------------------------------------


async def test_a_merge_map_names_the_preview_iterations_at_their_current_revisions(world):
    request = await build(world, ("POST", "/api/team-member-profiles/{profile_id}/merge"))
    previewed = request.body.pop("expected_revisions")
    one, *_ = sorted(previewed)
    await world.peer_change(request.scope)
    current = await world.revisions(request.scope)
    refused(await world.call(request, body_context=previewed), 409, "iteration_version_conflict")
    refused(await world.call(request, body_context={one: current[one]}), 409, "planning_scope_changed")
    # The map need not be the preview's copy: its iterations at the current revisions are accepted.
    await ok(await world.call(request, body_context=current))


async def test_a_merge_needs_its_body_context_and_a_header_cannot_replace_it(world):
    request = await build(world, ("POST", "/api/team-member-profiles/{profile_id}/merge"))
    observed = request.body.pop("expected_revisions")
    refused(await world.call(request, header=observed), 409, "planning_scope_changed")
    refused(await world.call(request, body_context={}), 409, "planning_scope_changed")
    # Only the preview's iterations are compared, so a header naming one more is not refused.
    await ok(await world.call(request, header={**observed, "999999": 1}, body_context=observed))


async def test_a_merge_that_changes_no_iteration_needs_no_context(world, monkeypatch):
    # Neither profile has a capacity row, so the preview's map is empty.
    survivor, source = [(await ok(await world.client.post(
        "/api/team-member-profiles", json={"display_name": display})))["id"] for display in ("Ana", "Ana B")]
    base = f"/api/team-member-profiles/{survivor}"
    preview = await ok(await world.client.get(f"{base}/merge-preview", params={"source_profile_id": source}))
    assert preview["expected_revisions"] == {}
    async with strict_versions(monkeypatch):
        await ok(await world.client.post(f"{base}/merge", json={
            "source_profile_id": source, "preview_digest": preview["preview_digest"], "reason": "Same person"}))


@pytest.mark.parametrize("key", WITH_BODY_CONTEXT, ids=name)
async def test_body_context_is_compared_with_the_header(world, monkeypatch, key):
    request = await build(world, key)
    observed = await world.revisions(request.scope)
    other = {iteration: revision + 1 for iteration, revision in observed.items()}
    refused(await world.call(request, header=observed, body_context=other), 409, "conflicting_revision_context")
    refused(await world.call(request, body_context=other), 409, "iteration_version_conflict")
    refused(await world.call(request, body_context={}), 409, "planning_scope_changed")
    refused(await world.call(request, header="not json", body_context=observed), 422, "invalid_revision_context")
    assert await world.revisions(request.scope) == observed
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, body_context=observed))


@pytest.mark.parametrize("key", WITH_BODY_CONTEXT, ids=name)
async def test_body_and_header_that_agree_are_accepted(world, monkeypatch, key):
    request = await build(world, key)
    observed = await world.revisions(request.scope)
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, header=observed, body_context=observed))


@pytest.mark.parametrize("key", WITH_BODY_CONTEXT, ids=name)
async def test_body_and_header_together_form_the_context(world, monkeypatch, key):
    request = await build(world, key)
    observed = await world.revisions(request.scope)
    one, *rest = sorted(observed)
    if rest:
        refused(await world.call(request, header={one: observed[one]}), 409, "planning_scope_changed")
        header, body = {one: observed[one]}, {iteration: observed[iteration] for iteration in rest}
    else:
        header, body = observed, {}
    async with strict_versions(monkeypatch):
        await ok(await world.call(request, header=header, body_context=body))


@pytest.mark.parametrize("key", sorted(key for key, write in OPERATIONS.items() if write.context == "header"),
                         ids=name)
async def test_a_body_context_is_not_read_where_the_header_is_the_only_input(world, monkeypatch, key):
    request = await build(world, key)
    observed = await world.revisions(request.scope)
    wrong = {iteration: revision + 7 for iteration, revision in observed.items()}
    async with strict_versions(monkeypatch):
        refused(await world.call(request, body_context=observed), 422, "mutation_revision_required")
        await ok(await world.call(request, header=observed, body_context=wrong))


async def test_reads_take_no_write_precondition(world, monkeypatch):
    first, _, _ = world.iterations
    ids = world.ids
    token = (await ok(await world.client.post("/api/team-capacity-transfers", json={
        "target_member_id": ids["sibling"], "sources": [{"member_id": ids["member"], "transferred_percent": 10}],
        "start_date": SECOND_MONDAY, "end_date": SECOND_FRIDAY, "reason": "Help"})))["group_token"]
    values = {"iteration_id": first, "profile_id": ids["profile"], "member_id": ids["member"],
              "actor_id": ids["removable"], "group_token": token}
    reads = [path for method, path in team_operations() if method == "GET"]
    before = await world.revisions(world.iterations)
    async with strict_versions(monkeypatch):
        for path in reads:
            url = path.format(**values)
            params = {"source_profile_id": ids["duplicate"]} if path.endswith("/merge-preview") else {}
            for headers in ({}, {HEADER: json.dumps({str(first): 999})}):
                response = await world.client.get(url, params=params, headers=headers)
                assert response.status_code == 200, f"{url} {headers}: {response.text}"
    assert await world.revisions(world.iterations) == before
