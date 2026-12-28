"""REST and MCP answer the same about delivery times, to the same people, and a report changes nothing else."""

import asyncio
from contextlib import asynccontextmanager, nullcontext
from datetime import timedelta
import json
import re

import httpx
import pytest
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app import mcp_server
from app.authority import internal_authority
from app.commands import command_transaction
from app.database import get_db, request_command_mode
from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.delivery_observation import DeliveryObservation
from app.models.execution_usage import ExecutionUsageRecord
from app.models.external_link import ExternalLink
from app.models.identity import Principal, ProjectMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.task_merge_approval import TaskMergeApproval
from app.models.time_entry import TimeEntry
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.delivery_evidence import delivery_evidence
from app.services.delivery_time_service import MAX_TASK_REPORTS, STAGES_RECORDED, DeliveryTimeService
from app.services.identity_service import digest
from app.services.task_timeline_service import TaskTimelineService
from app.utils.time import utc_now
from tests.support.delivery_time_world import R1, REPO, FakeActions, World, hold, local, ranked_waits, recorded_delivery, stage, waits
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401

PM_KEY, WORKER_KEY, FORMER_KEY, STRANGER_KEY, BLIND_KEY = (f"delivery-time-{name}-key" for name in (
    "pm", "worker", "former", "stranger", "blind"))
OBSERVER = "o" * 43
KEPT = (Task, Iteration, Project, AgentTaskAssignment, AgentRun, ExecutionUsageRecord, TaskMergeApproval, TimeEntry, ExternalLink,
        DeliveryObservation)


@asynccontextmanager
async def api(transport, factory, monkeypatch, *, base="https://test"):
    """One call through REST or MCP: whether it was accepted, and the answer or the refusal's text."""
    monkeypatch.setattr(mcp_server, "_session_factory", factory)
    server = mcp_server.create_mcp_server() if transport == "mcp" else None
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app()) if server else app
    async with server.session_manager.run() if server else nullcontext():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=application),
                                     base_url="http://localhost:8001" if server else base) as http:
            async def call(key, *, task=None, iteration=None, report=None):
                headers = {"X-Agent-API-Key": key} if key else {}
                if server:
                    tool = "agent_get_delivery_time" if report is None else "agent_record_delivery_stages"
                    arguments = {"task_id": task, **({"iteration_id": iteration} if report is None else {"payload": report})}
                    response = await http.post("/", headers={**headers, "Accept": "application/json, text/event-stream"}, json={
                        "jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments}})
                    assert response.status_code == 200, response.text
                    result = response.json()["result"]
                    if result["isError"]:
                        return False, result["content"][0]["text"]
                    return True, json.loads(result["content"][0]["text"])
                path = f"/api/tasks/{task}/delivery-stages" if report is not None else (
                    f"/api/tasks/{task}/delivery-time" if task else f"/api/iterations/{iteration}/delivery-time")
                response = await http.request("GET" if report is None else "POST", path, headers=headers, json=report)
                return (True, response.json()) if response.status_code == 200 else (False, f"{response.status_code} {response.text}")
            yield call


@pytest.fixture
async def team(managed_store):
    """A task with a worker, a former worker and a PM, beside agents and people who may do less."""
    factory, scenario, tokens, principals = managed_store
    task_id, project = scenario.tasks["active"], scenario.projects[0]
    actors = {}
    async with factory() as db:
        async def agent(name, key, role, scopes, membership, state=None):
            actor = AgentActor(name=name, display_name=name, role=role, api_key_hash=hash_api_key(key), scopes=json.dumps(scopes))
            db.add(actor)
            await db.flush()
            principal = Principal(kind="agent", display_name=name, agent_actor_id=actor.id)
            db.add(principal)
            await db.flush()
            db.add(ProjectMembership(principal_id=principal.id, project_id=project, role=membership))
            if state:
                db.add(AgentTaskAssignment(task_id=task_id, actor_id=actor.id, purpose="execution", state=state, task_version=1))
            actors[name] = actor.id
        work = ["work:execute", "events:write", "tasks:read"]
        await agent("time-pm", PM_KEY, "pm", ["planning:read", "planning:write"], "manager")
        await agent("time-worker", WORKER_KEY, "worker", work, "executor", "accepted")
        await agent("time-former", FORMER_KEY, "worker", work, "executor", "cancelled")
        await agent("time-stranger", STRANGER_KEY, "worker", work, "executor")
        await agent("time-blind", BLIND_KEY, "worker", ["runs:write"], "executor")
        db.add(UserSession(principal_id=principals[0], session_token_hash=digest(OBSERVER), access="observe", ip_address="192.0.2.9",
                           user_agent="observer", authenticated_at=utc_now(), expires_at=utc_now() + timedelta(hours=1)))
        await db.commit()
    return factory, scenario, tokens, actors, task_id


async def events_of(factory, task_id):
    async with factory() as db:
        with internal_authority(db):
            return [json.loads(row) for row in (await db.scalars(select(TaskEvent.payload).where(
                TaskEvent.task_id == task_id, TaskEvent.event_type == STAGES_RECORDED).order_by(TaskEvent.id))).all()]


async def kept(factory):
    """Every column of what a report must leave alone."""
    async with factory() as db:
        with internal_authority(db):
            found = {model.__tablename__: [tuple(row) for row in (await db.execute(
                select(model.__table__).order_by(model.__table__.c.id))).all()] for model in KEPT}
            found["events"] = await db.scalar(select(func.count()).select_from(TaskEvent).where(TaskEvent.event_type != STAGES_RECORDED))
            return found


def names(value):
    if isinstance(value, dict):
        yield from value
        for item in value.values():
            yield from names(item)
    elif isinstance(value, list):
        for item in value:
            yield from names(item)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_report_and_the_reads_change_nothing_else(team, monkeypatch, transport):
    factory, scenario, _, _, task_id = team
    async with api(transport, factory, monkeypatch) as call:
        assert (await call(PM_KEY, task=task_id))[0]  # First contact records who the agent is.
        assert (await call(WORKER_KEY, task=task_id))[0]
        before = await kept(factory)
        entries = [local(index, f"10:{index:02}", f"10:{index + 5:02}") for index in range(8)]
        entries += [local(8, "10:00", stage="ci"), hold(9, "11:00", "12:00")]
        ok, receipt = await call(WORKER_KEY, task=task_id, report={"entries": entries})
        assert ok and receipt == {"task_id": task_id, "recorded": 10, "unchanged": 0, "voided": 0}
        key = {name: entries[0][name] for name in ("source", "instance", "external_id")}
        ok, receipt = await call(PM_KEY, task=task_id, report={"void": [key]})
        assert ok and receipt["voided"] == 1
        answers = [await call(PM_KEY, task=task_id), await call(PM_KEY, iteration=scenario.iterations[0])]
    assert all(ok for ok, _ in answers)
    assert await kept(factory) == before
    assert [(event["count"], event["voided"]) for event in await events_of(factory, task_id)] == [(10, 0), (0, 1)]
    words = re.compile("effort|cost|price|token|usage|model|estimate")
    assert not [name for _, answer in answers for name in names(answer) if words.search(name)]


async def test_another_client_that_reports_the_same_job_adds_nothing(team, monkeypatch):
    factory, _, _, _, task_id = team
    async with api("rest", factory, monkeypatch) as rest, api("mcp", factory, monkeypatch) as mcp:
        assert (await rest(WORKER_KEY, task=task_id, report={"entries": [local(5, "10:00")]}))[0]
        assert (await mcp(FORMER_KEY, task=task_id, report={"entries": [local(5, None, "10:30")]}))[0]
        whole = {**local(5), "started_at": "2026-12-01T12:00:00+02:00", "finished_at": "2026-12-01T12:30:00+02:00"}
        ok, receipt = await mcp(FORMER_KEY, task=task_id, report={"entries": [whole]})
        assert ok and (receipt["recorded"], receipt["unchanged"]) == (0, 1)
        ok, read = await rest(PM_KEY, task=task_id)
    assert ok and len([item for item in read["entries"] if item["stage"] == "local_qualification"]) == 1
    row = stage(read, "local_qualification")
    assert (row["elapsed_seconds"], row["job_seconds"]) == (1800, 1800)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_agents_report_on_their_own_tasks_and_read_with_a_read_scope(team, monkeypatch, transport):
    factory, scenario, _, actors, task_id = team
    report = {"entries": [local(1, "10:00", "10:30")]}
    void = {"void": [{"source": "local-ci", "instance": "host-1", "external_id": "1"}]}
    async with api(transport, factory, monkeypatch) as call:
        for key, reads, reports in ((STRANGER_KEY, True, False), (BLIND_KEY, False, False), (FORMER_KEY, True, True)):
            for target in ({"task": task_id}, {"iteration": scenario.iterations[0]}):
                ok, answer = await call(key, **target)
                assert ok is reads, answer
            ok, answer = await call(key, task=task_id, report=report)
            assert ok is reports, answer
            if not reports:
                assert "403" in answer if transport == "rest" else "permission" in answer or "scope" in answer
        ok, answer = await call(FORMER_KEY, task=task_id, report=void)
        assert not ok, answer
        ok, answer = await call(PM_KEY, task=task_id, report=void)
        assert ok, answer
        ok, read = await call(PM_KEY, task=task_id)
    entry = next(item for item in read["entries"] if item["stage"] == "local_qualification")
    assert (entry["state"], entry["reported_by"], entry["voided_by"]) == (
        "voided", {"kind": "agent", "id": actors["time-former"]}, {"kind": "agent", "id": actors["time-pm"]})
    assert entry["received_at"] and entry["voided_at"]


async def test_people_read_and_report_within_their_projects(team, monkeypatch):
    factory, scenario, tokens, _, task_id = team
    iteration = scenario.iterations[0]
    paths = (f"/api/tasks/{task_id}/delivery-time", f"/api/iterations/{iteration}/delivery-time")
    report = {"entries": [local(1, "10:00", "10:30")]}
    async with factory() as db:
        with internal_authority(db):
            hidden = Task(title="Of the other project", project_id=scenario.projects[1], iteration_id=iteration)
            db.add(hidden)
            await db.flush()
            await DeliveryTimeService(db).record(hidden.id, _write(local(1, "08:00", "09:00")))
            await db.commit()
            hidden_id = hidden.id
    async with client(tokens[0], **{"Origin": "https://test", "X-CSRF-Token": "csrf-0"}) as editor:
        assert (await editor.post(paths[0].replace("time", "stages"), json=report)).status_code == 200
        void = {"void": [{"source": "local-ci", "instance": "host-1", "external_id": "1"}]}
        shown = (await editor.get(paths[1])).json()
        assert hidden_id not in {row["task_id"] for row in shown["tasks"]}
        assert stage(shown, "local_qualification")["elapsed_seconds"] == 1800
        assert (await editor.get(f"/api/tasks/{hidden_id}/delivery-time")).status_code == 404
        assert (await editor.post(paths[0].replace("time", "stages"), json=void)).status_code == 200
    async with client(tokens[1], **{"Origin": "https://test", "X-CSRF-Token": "csrf-1"}) as outsider:
        assert (await outsider.get(paths[0])).status_code == 404
        assert (await outsider.post(paths[0].replace("time", "stages"), json=report)).status_code == 404
    async with client(OBSERVER) as observer:
        assert [(await observer.get(path)).status_code for path in paths] == [200, 200]
        assert (await observer.post(paths[0].replace("time", "stages"), json=report)).status_code == 403


async def test_a_person_outside_the_project_does_not_find_its_iteration(team):
    factory, scenario, _, _, _ = team
    async with factory() as db:
        with internal_authority(db):
            elsewhere = Project(name="Elsewhere")
            person = Principal(kind="human", display_name="Elsewhere")
            db.add_all([elsewhere, person])
            await db.flush()
            db.add(ProjectMembership(principal_id=person.id, project_id=elsewhere.id, role="manager"))
            db.add(UserSession(principal_id=person.id, session_token_hash=digest("e" * 43), csrf_token="csrf-e", ip_address="192.0.2.1",
                               user_agent="browser", authenticated_at=utc_now(), expires_at=utc_now() + timedelta(hours=1)))
            await db.commit()
    async with client("e" * 43) as outsider:
        assert (await outsider.get(f"/api/iterations/{scenario.iterations[0]}/delivery-time")).status_code == 404


def _write(*entries):
    from app.schemas.delivery_time import DeliveryStagesWrite
    return DeliveryStagesWrite.model_validate({"entries": list(entries)})


SECRET = "pmag_" + "aB3" * 14
CLAIM = "0123456789abcdef" * 3
MARKER = "marker-text-of-the-work"


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_nothing_private_goes_into_a_report_or_out_of_a_read(team, monkeypatch, transport):
    factory, _, _, actors, task_id = team
    good = local(1, "10:00", "10:30")
    wait = hold(1, "10:00", "10:30")
    refused = [{**good, "prompt": MARKER}, {**good, "name": MARKER}, {**good, "source": "github"}, {**good, "external_id": "a b"},
               {**good, "external_id": SECRET}, {**wait, "evidence_url": f"{REPO}/{SECRET}"}, {**good, "instance": CLAIM},
               {**wait, "evidence_url": "javascript:alert(1)"}, {**wait, "evidence_url": f"{REPO}/issues/7?key=1"},
               {**good, "stage": "review"}]
    async with factory() as db:
        with internal_authority(db):
            run = AgentRun(task_id=task_id, actor_id=actors["time-worker"], status="succeeded", summary=MARKER, error=MARKER,
                           started_at=utc_now(), ended_at=utc_now(), commit_url=f"{REPO}/commit/{R1}")
            db.add(run)
            for kind in ("agent.blocker", "agent.verification_verdict"):
                db.add(TaskEvent(task_id=task_id, event_type=kind, actor_type="agent", actor_id=actors["time-worker"],
                                 payload=json.dumps({"blocker": MARKER, "reason": MARKER, "evidence": {"text": MARKER}})))
            await db.commit()
    async with api(transport, factory, monkeypatch) as call:
        for entry in refused:
            ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [entry]})
            assert not ok and ("422" in answer[:4] if transport == "rest" else "agent_validation_error" in answer), (entry, answer)
            assert not [value for value in (SECRET, CLAIM, MARKER, "a b") if value in answer]
        assert await events_of(factory, task_id) == []
        ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [{**good, "revision": "0123456789abcdef" * 4}]})
        assert ok, answer
        ok, read = await call(PM_KEY, task=task_id)
    from app.schemas.delivery_time import DeliveryTimeEntry, DeliveryTimeResponse
    assert ok and MARKER not in json.dumps(read)
    assert set(read) == set(DeliveryTimeResponse.model_fields)
    assert all(set(item) == set(DeliveryTimeEntry.model_fields) for item in read["entries"])


async def test_an_attempt_of_another_task_is_refused(team, monkeypatch):
    factory, scenario, _, actors, task_id = team
    async with factory() as db:
        with internal_authority(db):
            other = AgentRun(task_id=scenario.tasks["other_project"], actor_id=actors["time-pm"], status="running",
                             pr_url=f"{REPO}/pull/4711")
            db.add(other)
            await db.commit()
            run_id = other.id
    async with api("rest", factory, monkeypatch) as rest, api("mcp", factory, monkeypatch) as mcp:
        for call in (rest, mcp):
            ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [local(1, "10:00", run_id=run_id)]})
            assert not ok and ("422" in answer[:4] or "agent_validation_error" in answer) and "4711" not in answer
    assert await events_of(factory, task_id) == []


async def test_a_task_takes_a_bounded_number_of_reports(team, monkeypatch):
    factory, _, _, _, task_id = team
    async with factory() as db:
        with internal_authority(db):
            for index in range(MAX_TASK_REPORTS - 1):
                await DeliveryTimeService(db).record(task_id, _write(local(index, "10:00", "10:01")))
            await db.commit()
    async with api("rest", factory, monkeypatch) as call:
        assert (await call(PM_KEY, task=task_id, report={"entries": [hold("long", "00:00", "20:00")]}))[0]
        ok, answer = await call(PM_KEY, task=task_id, report={"entries": [local("more", "10:00", "10:01")]})
        assert not ok and answer.startswith("409") and "delivery_report_limit" in answer
        assert len(await events_of(factory, task_id)) == MAX_TASK_REPORTS
        assert waits((await call(PM_KEY, task=task_id))[1], "publication_hold")
        ok, answer = await call(PM_KEY, task=task_id, report={
            "void": [{"source": "local-ci", "instance": "host-1", "external_id": "long"}]})
        assert ok, answer
        read = (await call(PM_KEY, task=task_id))[1]
    assert not waits(read, "publication_hold")
    assert any(item["state"] == "voided" for item in read["entries"] if item["reason"] == "publication_hold")


@pytest.mark.parametrize("change", [{"revision": "2" * 40}, {"stage": "ci"}])
async def test_a_known_id_keeps_what_it_was_reported_for(team, monkeypatch, change):
    factory, _, _, _, task_id = team
    async with api("rest", factory, monkeypatch) as call:
        assert (await call(WORKER_KEY, task=task_id, report={"entries": [local(1, "10:00")]}))[0]
        ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [{**local(1, None, "10:30"), **change}]})
        assert not ok and "delivery_report_contradicts" in answer
        await call(PM_KEY, task=task_id, report={"void": [{"source": "local-ci", "instance": "host-1", "external_id": "1"}]})
        ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [local(1, None, "10:30")]})
        assert not ok and "delivery_report_voided" in answer


async def test_the_timeline_shows_origin_and_numbers_only(team, monkeypatch):
    factory, _, _, _, task_id = team
    async with api("rest", factory, monkeypatch) as call:
        await call(WORKER_KEY, task=task_id, report={"entries": [local(1, "10:00")]})
    async with factory() as db:
        with internal_authority(db):
            page = await TaskTimelineService(db).page(task_id)
    item = next(item for item in page["items"] if item["title"] == STAGES_RECORDED)
    assert item["payload"] == {"origin": "reported", "count": 1, "voided": 0} and item["actor_name"] == "time-worker"


@pytest.mark.postgresql
@pytest.mark.allow_network
async def test_both_databases_and_both_transports_give_equal_bodies(db_session_factory, postgres_schema_database, monkeypatch):
    engine = create_async_engine(postgres_schema_database.url)
    bodies = {"task": [], "iteration": []}
    try:
        for factory in (db_session_factory, async_sessionmaker(engine, expire_on_commit=False)):
            github = FakeActions().install(monkeypatch)
            async with factory() as db:
                world = World(db)
                task = await recorded_delivery(world, github)
                reader = AgentActor(name="time-reader", display_name="Reader", role="pm", api_key_hash=hash_api_key(PM_KEY),
                                    scopes=json.dumps(["tasks:read"]))
                db.add(reader)
                other = World(db)
                other.actors = 100
                await ranked_waits(other, github)
                shown = (await delivery_evidence(db, [task]))[task.id]
                target = {"task": {"task": task.id}, "iteration": {"iteration": other.iteration.id}}

            monkeypatch.setitem(app.dependency_overrides, get_db, _database(factory))
            for transport in ("rest", "mcp"):
                async with api(transport, factory, monkeypatch) as call:
                    for name, arguments in target.items():
                        ok, body = await call(PM_KEY, **arguments)
                        assert ok, body
                        bodies[name].append(body)
    finally:
        await engine.dispose()
    for found in bodies.values():
        assert len(found) == 4 and all(body == found[0] for body in found)
    moments = [value for body in (bodies["task"][0], bodies["iteration"][0]) for value in _moments(body)]
    assert moments and all(value.endswith("Z") for value in moments)
    read = bodies["task"][0]
    for value, stored in ((read["submitted_at"], shown.submission.submitted_at), (read["merged_at"], shown.merge.merged_at),
                          (read["first_commit_to_acceptance"]["finished_at"], task.accepted_at)):
        assert value == stored.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _database(factory):
    from starlette.requests import Request

    async def isolated(request: Request):
        async with factory() as db:
            async with command_transaction(db, mode=await request_command_mode(request)):
                yield db
    return isolated


def _moments(value, name=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _moments(item, key)
    elif isinstance(value, list):
        for item in value:
            yield from _moments(item, name)
    elif name.endswith("_at") and value is not None:
        yield value


async def test_two_equal_reports_at_once_leave_one_record(team, monkeypatch, request):
    factory, _, _, _, task_id = team
    if "postgresql" not in request.node.name:
        pytest.skip("SQLite admits one writer at a time")
    lock, first = DeliveryTimeService._lock, asyncio.Event()

    async def held(self, locked):
        if first.is_set():
            await lock(self, locked)
            return
        first.set()
        await lock(self, locked)
        async with factory() as other:
            while not await other.scalar(text("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
                                              " AND wait_event_type = 'Lock'")):
                await asyncio.sleep(0.01)
                await other.rollback()
    monkeypatch.setattr(DeliveryTimeService, "_lock", held)
    async with api("rest", factory, monkeypatch) as call:
        report = {"entries": [local(1, "10:00", "10:30")]}
        assert (await call(PM_KEY, task=task_id))[0] and (await call(WORKER_KEY, task=task_id))[0]
        answers = await asyncio.wait_for(asyncio.gather(*(call(key, task=task_id, report=report) for key in (WORKER_KEY, FORMER_KEY))), 30)
        assert [ok for ok, _ in answers] == [True, True] and sorted(answer["recorded"] for _, answer in answers) == [0, 1]
        read = (await call(PM_KEY, task=task_id))[1]
    assert len(await events_of(factory, task_id)) == 1 and stage(read, "local_qualification")["elapsed_seconds"] == 1800
