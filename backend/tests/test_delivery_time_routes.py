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
from app.services.delivery_time_service import MAX_TASK_REPORT_ENTRIES, STAGES_RECORDED, DeliveryTimeService
from app.services.external_link_service import ExternalLinkService
from app.services.identity_service import digest
from app.services.task_timeline_service import TaskTimelineService
from app.utils.time import utc_now
from tests.support.delivery_time_world import R1, REPO, FakeActions, World, hold, job, local, ranked_waits, recorded_delivery, stage, waits
from tests.support.routes import api_mutation_operations
from tests.test_delivery_evidence import PM_KEY as EVIDENCE_PM_KEY, command, pull, submission_body, team as delivery_team, webhook
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import SHA_A, SHA_B, github  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_schedule_follows_actual_dates import _begin_next, _client as work_client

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
        # GitHub's names of jobs are free text of the repository.
        github = FakeActions().install(monkeypatch)
        github.pull()
        github.run(1, job(1, "10:00", "10:30", name="deploy pmag_abcdefgh12345678"))
        async with factory() as db:
            with internal_authority(db):
                await ExternalLinkService(db).create_task_github_link(task_id, f"{REPO}/pull/39", commit=False)
                await db.commit()
        async with client() as http:
            caught = await http.post(f"/api/tasks/{task_id}/github-reconciliation/catch-up", headers={"X-Agent-API-Key": PM_KEY})
            assert caught.status_code == 200, caught.text
        ok, read = await call(PM_KEY, task=task_id)
        named = [item["name"] for item in read["entries"] if item["stage"] == "ci"]
        assert len(named) == 1 and named[0].startswith("deploy ")
        assert "pmag_abcdefgh" not in json.dumps([read, await events_of(factory, task_id)])
    from app.schemas.delivery_time import DeliveryTimeEntry, DeliveryTimeResponse
    assert ok and MARKER not in json.dumps(read)
    assert set(read) == set(DeliveryTimeResponse.model_fields)
    assert all(set(item) == set(DeliveryTimeEntry.model_fields) for item in read["entries"])


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_time_outside_the_calendar_in_utc_is_refused_like_any_wrong_time(team, monkeypatch, transport):
    factory, _, _, _, task_id = team
    async with api(transport, factory, monkeypatch) as call:
        _, usual = await call(WORKER_KEY, task=task_id, report={"entries": [{**local(1), "started_at": "soon"}]})
        for name, value in (("started_at", "0001-01-01T00:00:00+01:00"), ("finished_at", "9999-12-31T23:59:59-01:00")):
            ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [{**local(1), name: value}]})
            assert not ok and "outside the calendar" in answer and value not in answer, answer
            if transport == "rest":
                assert answer[:3] == usual[:3] == "422"
                shapes = [json.loads(text[4:]) for text in (answer, usual)]
                assert shapes[0].keys() == shapes[1].keys() and type(shapes[0]["detail"]) is type(shapes[1]["detail"])
            else:
                assert "agent_validation_error" in answer and "agent_validation_error" in usual
    assert await events_of(factory, task_id) == []


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_number_is_no_time(team, monkeypatch, transport):
    """Read as seconds since 1970 it would be stored as a time that nobody meant."""
    factory, _, _, _, task_id = team
    async with api(transport, factory, monkeypatch) as call:
        _, usual = await call(WORKER_KEY, task=task_id, report={"entries": [{**local(1), "started_at": "soon"}]})
        for name in ("started_at", "finished_at"):
            for value in (0, 1796119200, "0", "1796119200", True):
                ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [{**local(1), name: value}]})
                assert not ok and "1796119200" not in answer and "1970" not in answer, answer
                if transport == "rest":
                    assert answer[:3] == usual[:3] == "422"
                    assert json.loads(answer[4:]).keys() == json.loads(usual[4:]).keys()
                else:
                    assert "agent_validation_error" in answer and "agent_validation_error" in usual
    assert await events_of(factory, task_id) == []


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


async def test_a_task_takes_a_bounded_number_of_entries(team, monkeypatch):
    factory, scenario, _, _, task_id = team
    held = scenario.tasks["planned"]

    def report(name, count):
        return {"entries": [local(f"{name}-{index}", "10:00", "10:01") for index in range(count)]}

    def void(name):
        return {"void": [{"source": "local-ci", "instance": "host-1", "external_id": name}]}
    async with factory() as db:
        with internal_authority(db):
            for index in range(19):
                await DeliveryTimeService(db).record(task_id, _write(*report(index, 100)["entries"]))
            await db.commit()
    async with api("rest", factory, monkeypatch) as call:
        assert (await call(PM_KEY, task=held, report={"entries": [hold("long", "00:00", "20:00")]}))[0]
        assert waits((await call(PM_KEY, task=held))[1], "publication_hold")
        assert (await call(PM_KEY, task=held, report=void("long")))[0]
        read = (await call(PM_KEY, task=held))[1]

        async def recorded(body):
            ok, answer = await call(PM_KEY, task=task_id, report=body)
            if not ok:
                assert answer.startswith("409") and "delivery_report_limit" in answer
            return answer["recorded"] if ok else None
        assert await recorded(report("a", 50)) == 50
        assert await recorded(report("b", 100)) is None
        assert sum(event["count"] for event in await events_of(factory, task_id)) == 1950
        assert await recorded(report("c", 50)) == 50
        assert await recorded(report("d", 1)) is None
        assert await recorded(report("a", 1)) == 0
        assert (await call(PM_KEY, task=task_id, report=void("a-0")))[0]
        assert sum(event["count"] for event in await events_of(factory, task_id)) == MAX_TASK_REPORT_ENTRIES == 2000
    assert not read["largest_waits"]
    assert any(item["state"] == "voided" for item in read["entries"] if item["reason"] == "publication_hold")


@pytest.mark.parametrize("change", ["revision", "stage", "run_id", "reason", "evidence_url"])
async def test_a_known_id_keeps_what_it_was_reported_for(team, monkeypatch, change):
    factory, _, _, actors, task_id = team
    async with factory() as db:
        with internal_authority(db):
            runs = [AgentRun(task_id=task_id, actor_id=actors["time-worker"], status="canceled") for _ in range(2)]
            db.add_all(runs)
            await db.commit()
            run_ids = [run.id for run in runs]
    entry = hold if change in {"reason", "evidence_url"} else local
    other = {"revision": "2" * 40, "stage": "ci", "run_id": run_ids[1], "reason": "quota", "evidence_url": f"{REPO}/issues/8"}[change]
    async with api("rest", factory, monkeypatch) as call:
        assert (await call(WORKER_KEY, task=task_id, report={"entries": [entry(1, "10:00", run_id=run_ids[0])]}))[0]
        ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [{**entry(1, None, "10:30"), change: other}]})
        assert not ok and answer.startswith("409") and "delivery_report_contradicts" in answer
        assert len(await events_of(factory, task_id)) == 1
        await call(PM_KEY, task=task_id, report={"void": [{"source": "local-ci", "instance": "host-1", "external_id": "1"}]})
        ok, answer = await call(WORKER_KEY, task=task_id, report={"entries": [local(1, None, "10:30")]})
        assert not ok and "delivery_report_voided" in answer


async def test_no_other_task_write_opens_with_the_scopes_that_report_stages(team):
    """Every other write below /tasks still asks an agent for a task or planning write scope."""
    factory, _, _, _, task_id = team
    async with factory() as db:
        with internal_authority(db):
            worker = await db.scalar(select(AgentActor).where(AgentActor.name == "time-worker"))
            worker.scopes = json.dumps(["work:execute", "verification:write", "events:write", "runs:write"])
            await db.commit()
    writes = sorted((method, path) for path, method, _ in api_mutation_operations() if path.startswith("/api/tasks/{task_id}"))
    assert ("POST", "/api/tasks/{task_id}/delivery-stages") in writes and len(writes) > 20
    opened = []
    async with client() as http:
        for method, path in writes:
            target = re.sub(r"\{[a-z_]+\}", "1", path.replace("{task_id}", str(task_id)))
            response = await http.request(method, target, headers={"X-Agent-API-Key": WORKER_KEY}, json={})
            if response.status_code != 403 or response.json()["detail"]["code"] != "agent_scope_required":
                opened.append(path.removeprefix("/api/tasks/{task_id}"))
    assert opened == ["/delivery-stages", "/status"]  # The status route has always checked the action itself.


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


@pytest.mark.parametrize("delivery_store", [  # SQLite admits one writer at a time.
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])], indirect=True)
async def test_two_equal_reports_at_once_leave_one_record(team, monkeypatch):
    factory, _, _, _, task_id = team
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


async def test_the_work_commands_leave_a_history_without_a_stranger_s_review(delivery_store, monkeypatch, github):  # noqa: F811
    """Begun, submitted, rejected, submitted again, approved, merged and closed by the agents' own commands."""
    factory, scenario, _ = delivery_store
    ids, _ = await delivery_team(factory, scenario)
    task_id = ids["work"]
    worker, reviewer = scenario.actor_keys

    async def version():
        async with factory() as db:
            return (await db.get(Task, task_id)).version

    async with work_client() as http:
        async def assign(purpose, actor, receipt, **values):
            return await command(http, EVIDENCE_PM_KEY, "POST", "/api/agent/assignments", {
                "task_id": task_id, "actor_id": actor, "purpose": purpose, "expected_task_version": await version(), **values}, receipt)

        async def verdict(assignment, sha, value, receipt, **extra):
            return await command(http, reviewer, "POST", "/api/agent/me/reviews/verdict", {
                "assignment_id": assignment["id"], "expected_task_version": await version(), "verdict": value,
                "evidence": {"reviewed_head": sha}, **extra}, receipt)

        first = await _begin_next(http, scenario, "begin-first")
        await command(http, worker, "POST", "/api/agent/me/work/submit", submission_body(first, SHA_A), "submit-first")
        await verdict(await assign("verification", scenario.actors[1], "review-first"), SHA_A, "reject", "reject",
                      reason="A row is missing", rework_actor_id=scenario.actors[0])
        async with factory() as db:  # The PM dispatches the rework for the task as it is now.
            rework = await db.scalar(select(AgentTaskAssignment.id).where(
                AgentTaskAssignment.task_id == task_id, AgentTaskAssignment.purpose == "execution", AgentTaskAssignment.state == "queued"))
            queue_revision = (await db.get(AgentActor, scenario.actors[0])).queue_revision
        await command(http, EVIDENCE_PM_KEY, "PATCH", f"/api/agent/assignments/{rework}",
                      {"state": "cancelled", "expected_queue_revision": queue_revision}, "cancel-rework")
        await assign("execution", scenario.actors[0], "dispatch-rework", queue_class="rework")
        second = await _begin_next(http, scenario, "begin-second")
        await command(http, worker, "POST", "/api/agent/me/work/submit", submission_body(second, SHA_B), "submit-second")
        await webhook(factory, "opened", pull(SHA_B), "opened")
        assignment = await assign("verification", scenario.actors[1], "review-second")
        approved = await verdict(assignment, SHA_B, "pass", "pass")
        await webhook(factory, "merged", pull(SHA_B, updated="2099-07-01T12:00:00Z", merged=True))
        await command(http, reviewer, "POST", "/api/agent/me/reviews/merge-close", {
            "assignment_id": assignment["id"], "approval_id": approved["merge_approval"]["id"]}, "close")
        read = (await http.get(f"/api/tasks/{task_id}/delivery-time", headers={"X-Agent-API-Key": EVIDENCE_PM_KEY})).json()
    reviews = [(item["outcome"], item["state"], item["superseded"]) for item in read["entries"] if item["stage"] == "review"]
    assert reviews == [("failed", "timed", True), ("passed", "timed", False)]
    assert [(item["run_id"], item["state"]) for item in read["entries"] if item["stage"] == "preparation"] == [
        (first["run"]["id"], "timed"), (second["run"]["id"], "timed")]
    missing = {item["stage"] for item in read["missing"]}
    assert missing == {"first_commit", "local_qualification", "ci", "main_checks", "deployment"}
    assert read["first_commit_to_acceptance"]["finished_at"] and not read["open_waits"]
