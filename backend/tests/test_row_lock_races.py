"""Usage reports, comments, time entries and worker events beside planning and work commands on the same task.

Every pair is sent one after the other in both orders, and then raced with the first request stopped at each kind
of lock. A race must end as one of the two orders does: the same answers, the same saved rows, no deadlock.
"""

import asyncio
from contextlib import asynccontextmanager
from datetime import timedelta
import hashlib
import hmac
from itertools import product
import json
import re
from types import SimpleNamespace

import httpx
import psycopg
import pytest
from sqlalchemy import event, select, text, update
from sqlalchemy.util import await_only

from app.commands import plan_lock_round
from app.config import get_settings
from app.database import Base
from app.main import app
from app.models.agent import AgentActor, AgentRun
from app.models.execution_usage import ExecutionUsageRecord
from app.models.external_link import ExternalLink
from app.models.identity import IdentitySubject, Principal, ProjectMembership, WorkspaceMembership
from app.models.iteration import Iteration
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.models.project import Initiative, Project
from app.models.task import Task
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.identity_service import digest
from app.utils.time import utc_now
from tests.support.lock_races import (
    LIMIT, LOCKING_READ, WHO, RawTransaction, answer, prepared, stop_after_a_given_back_round, until_waiting, waiting,
)
from tests.test_github_reconciliation import _delivery_payload
from tests.test_live_attempt_updates import (  # noqa: F401 - fixtures
    DISPATCH, NEW, OPERATOR_KEY, OTHER_BRIEF, PULL, RENEW, SUBMIT, attempt, db_session_factory,
)
from tests.test_review_provenance_transports import databases

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")
postgresql = pytest.mark.parametrize("db_session_factory", [
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])], indirect=True)
PERSON, SECRET = "h" * 43, "secret-of-this-test-module"


@pytest.fixture
def world(request, attempt, db_session, monkeypatch):
    """An open attempt with a recorded pull request head, a person who may write, and copies of its database."""
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", OPERATOR_KEY)
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", SECRET)
    monkeypatch.setenv("TIME_ENTRIES_ENABLED", "true")
    monkeypatch.setenv("CORS_ORIGINS", '["https://test"]')

    @asynccontextmanager
    async def start(place="iteration"):
        async with attempt() as work:
            get_settings.cache_clear()
            await work.update(NEW)
            scene = await arrange(work, place)
            await db_session.rollback()
            await db_session.close()

            async def saved(session):
                task = await session.get(Task, work.task_id)
                records = (await session.scalars(select(ExecutionUsageRecord).order_by(ExecutionUsageRecord.id))).all()
                return {"task": task and (task.status, task.version, task.blocked_reason),
                        "usage": [(row.report_id, row.sequence, row.iteration_id, row.project_id) for row in records]}

            async with prepared(request, work.factory, saved) as races:
                yield SimpleNamespace(work=work, races=races, send=requests(work, scene), scene=scene)
    return start


async def arrange(work, place):
    """The rest of the world: a person, a second iteration, and where the task is."""
    run = work.receipt["run"]["id"]
    async with work.factory() as session:
        task = await session.get(Task, work.task_id)
        person = Principal(kind="human", display_name="Reader")
        first = await session.get(Iteration, task.iteration_id)
        second = Iteration(name="Next", start_date=first.start_date, end_date=first.end_date,
                           project_id=first.project_id, calendar_id=first.calendar_id)
        session.add_all([person, second])
        await session.flush()
        session.add_all([
            IdentitySubject(principal_id=person.id, issuer="https://issuer.example", subject="reader"),
            ProjectMembership(principal_id=person.id, project_id=task.project_id, role="editor"),
            UserSession(principal_id=person.id, session_token_hash=digest(PERSON), csrf_token="csrf", user_agent="test",
                        ip_address="192.0.2.1", authenticated_at=utc_now(), last_seen_at=utc_now(),
                        expires_at=utc_now() + timedelta(hours=1))])
        if place == "team":
            team = OperatingTeam(name="Everyone")
            session.add(team)
            await session.flush()
            agents = (await session.scalars(select(AgentActor.id).where(AgentActor.profile_id.is_not(None)))).all()
            session.add_all([OperatingTeamMember(team_id=team.id, agent_id=agent) for agent in agents])
            await session.execute(text(f"UPDATE projects SET team_override_id = {team.id} WHERE id = {task.project_id}"))
        if place.startswith("ended"):
            # The time comes from the application's clock, which the database does not share.
            await session.execute(update(AgentRun).where(AgentRun.id == run).values(status="succeeded", ended_at=utc_now()))
        # A session that the run declared first, so that a further one adds a row that names the task.
        changes = [f"UPDATE agent_runs SET harness_kind = 'codex', harness_session_id = 's-1' WHERE id = {run}"]
        if place.startswith("ended"):
            changes += [
                f"UPDATE agent_task_assignments SET state = 'fulfilled' WHERE task_id = {task.id}",
                f"UPDATE tasks SET status = 'planned', claimed_by = NULL, claim_id = NULL, claim_expires_at = NULL WHERE id = {task.id}"]
        if place.endswith("backlog"):
            changes.append(f"UPDATE tasks SET iteration_id = NULL, assignee_id = NULL WHERE id = {task.id}")
        for change in changes:
            await session.execute(text(change))
        await session.commit()
        await session.refresh(task)
        return SimpleNamespace(
            run=run, task=task.id, version=task.version, project=task.project_id, assignee=task.assignee_id,
            iterations=(first.id, second.id), other=work.scope.prerequisite.id, now=utc_now().isoformat(),
            worker=work.scope.worker.id, reviewer=work.scope.reviewer.id, reviewer_profile=work.scope.reviewer.profile_id)


def requests(work, scene):
    """Every request of this module by name, on the routes that agents and people use."""
    fence = {name: work.receipt[name] for name in ("claim_id", "claim_generation")}
    task, run = f"/api/tasks/{scene.task}", f"/api/agent/runs/{scene.run}"
    pull = work.pull(NEW)

    async def send(method, path, body=None, *, base="http://localhost:8001", cookies=None, content=None, **headers):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=base, cookies=cookies) as client:
            return await client.request(method, path, json=body, content=content,
                                        headers={name.replace("_", "-"): value for name, value in headers.items()})

    def agent(path, body, key, by=work.scope.wk):
        return lambda: send("POST", path, body, X_Agent_API_Key=by, Idempotency_Key=f"race-{key}")

    def person(method, path, body):
        return lambda: send(method, path, body, base="https://test", cookies={"workchord_session": PERSON},
                            X_CSRF_Token="csrf", Origin="https://test")

    def operator(method, path, body=None):
        async def planned():
            async with work.factory() as session:
                revision = await session.scalar(text(f"SELECT revision FROM iterations WHERE id = {scene.iterations[0]}"))
            values = body(revision) if callable(body) else body
            return await send(method, path, values, X_Admin_API_Key=OPERATOR_KEY,
                              X_Expected_Revisions=json.dumps({str(scene.iterations[0]): revision}))
        return planned

    def report(name, *, tokens=5, previous=None, by=work.scope.wk):
        return agent(f"{run}/usage", {
            "report_id": name, "source": "runtime", "provenance": "runtime_metered", "reporting_mode": "attempt_total",
            "interval_start": scene.now, "interval_end": scene.now, "coverage": "complete",
            "quantities": {"tokens": tokens}, "expected_previous_digest": previous}, f"usage-{name}-{tokens}", by)

    def webhook(action, payload):
        async def deliver():
            content = json.dumps(_delivery_payload(action, payload)).encode()
            signature = "sha256=" + hmac.new(SECRET.encode(), content, hashlib.sha256).hexdigest()
            return await send("POST", "/api/github/webhooks", content=content, X_GitHub_Event="pull_request",
                              X_GitHub_Delivery="race-delivery", X_Hub_Signature_256=signature, Content_Type="application/json")
        return deliver

    async def dispatch():
        return await send("POST", DISPATCH[1], {
            "actor_id": scene.reviewer, "task_id": scene.task, "purpose": "verification",
            "reviewer_profile_id": scene.reviewer_profile, "expected_task_version": scene.version},
            X_Agent_API_Key=work.scope.pk, Idempotency_Key="race-dispatch", X_Agent_Rationale="Schedule the review",
            X_Correlation_ID="race-dispatch")

    async def postpone():
        async with work.factory() as session:
            held = (await session.scalars(text(
                f"SELECT id FROM agent_task_assignments WHERE task_id = {scene.task} AND state IN ('queued', 'accepted') ORDER BY id"))).all()
        return await send("POST", f"{task}/postpone", {
            "reason": "Wait", "expected_version": scene.version, "expected_claim_generation": fence["claim_generation"],
            "requirements": [{"kind": "owner_decision", "description": "Is it still wanted?"}],
            "expected_running_run_ids": [scene.run], "expected_live_assignment_ids": held}, X_Admin_API_Key=OPERATOR_KEY)

    return {
        "report": report("first"), "report_of": report,
        "comment": person("POST", f"{task}/comments", {"body": "Hello"}),
        "time": person("POST", "/api/time-entries", {
            "project_id": scene.project, "task_id": scene.task, "request_id": "6f2d9a52-6d0f-4b0e-9f3b-1d0c4c1f2a11",
            "work_date": "2026-10-07", "timezone": "UTC", "minutes": 15, "note": "Read it"}),
        "progress": agent(f"/api/agent/tasks/{scene.task}/events",
                          {"event_type": "agent.progress", "payload": {"message": "half"}, **fence}, "progress"),
        "blocker": agent(f"/api/agent/tasks/{scene.task}/events",
                         {"event_type": "agent.blocker", "payload": {"reason": "stuck", "message": "stuck"}, **fence}, "blocker"),
        "run_event": agent(f"{run}/events", {"event_type": "agent.progress", "message": "half", "payload": {},
                                             "idempotency_key": "race-run-event", **fence}, "run-event"),
        "session": agent(f"/api/agent/me/runs/{scene.run}/harness-sessions", {"kind": "codex", "session_id": "s-2"}, "session"),
        "submit": agent(SUBMIT[1], work.submission(NEW), "submit"),
        "renew": agent(RENEW[1], work.body(), "renew"),
        "brief": operator("PUT", f"{task}/brief", {
            "expected_version": scene.version, "brief": OTHER_BRIEF.model_dump(mode="json", exclude_unset=True)}),
        "webhook": webhook("edited", pull),
        "merged_webhook": webhook("closed", {**pull, "state": "closed", "merged": True, "merged_at": "2026-07-01T10:30:00Z"}),
        "dispatch": dispatch,
        "postpone": postpone,
        "assign": operator("PUT", task, {"assignee_id": scene.assignee, "priority": 3, "expected_version": scene.version}),
        "create": operator("POST", f"/api/iterations/{scene.iterations[0]}/tasks", lambda revision: {
            "title": "Another", "project_id": scene.project, "assignee_id": scene.assignee, "expected_revision": revision}),
        "delete_task": operator("DELETE", task),
        "delete_iteration": operator("DELETE", f"/api/iterations/{scene.iterations[0]}"),
        "delete_project": operator("DELETE", f"/api/projects/{scene.project}?detach_tasks=true"),
    }


async def race_all(world, place, name, others):
    async with world(place) as scene:
        first, holds = scene.send[name], await scene.races.holds(scene.send[name])
        assert holds
        one_writer = scene.races.factory.kw["bind"].dialect.name == "sqlite"
        for other in others:
            second = scene.send[other]
            before = await scene.races.one_after_the_other(first, second)
            answer_after, answer_other, saved_after = await scene.races.one_after_the_other(second, first)
            orders = [before, (answer_other, answer_after, saved_after)]
            for order in orders:
                assert not any(isinstance(value, str) or value == 500 for value in order[:2]), (other, order)
            for hold in holds[:1] if one_writer else holds:
                got = await scene.races.race(first, second, hold)
                assert got in orders, (name, "stopped after statement", hold, other, got, orders)
            other_holds = await scene.races.holds(second)
            for hold in other_holds[:1] if one_writer else other_holds:
                answer_other, answer_first, saved = await scene.races.race(second, first, hold)
                assert (answer_first, answer_other, saved) in orders, (
                    other, "stopped after statement", hold, name, (answer_first, answer_other, saved), orders)


@postgresql
@pytest.mark.parametrize("place,name,others", [
    ("iteration", "report", ["submit", "brief", "webhook", "dispatch"]),
    ("iteration", "run_event", ["renew"]),
    ("iteration", "session", ["submit", "delete_iteration"]),
    ("iteration", "progress", ["postpone"]),
    ("iteration", "blocker", ["dispatch"]),
    ("backlog", "report", ["brief"]),
    ("backlog", "comment", ["brief"]),
    ("backlog", "time", ["brief"]),
    ("backlog", "progress", ["webhook"]),
    ("team", "progress", ["assign"]),
    ("team", "report", ["create"]),
    ("ended", "report", ["delete_project"]),
    ("ended_backlog", "report", ["delete_task"]),
], ids=lambda value: value if isinstance(value, str) else "+".join(value))
async def test_a_race_ends_like_one_of_the_two_orders(world, place, name, others):
    await race_all(world, place, name, others)


@pytest.mark.sqlite
@pytest.mark.parametrize("name", ["report", "comment", "progress"])
async def test_a_race_on_sqlite_ends_like_one_of_the_two_orders(world, name):
    await race_all(world, "iteration", name, ["submit", "brief"])


@postgresql
async def test_a_report_a_run_event_and_a_dispatch_do_not_wait_for_each_other_in_a_circle(world):
    async with world() as scene, scene.races.database() as engine:
        locked, go_on = asyncio.Event(), asyncio.Event()

        def after(_connection, _cursor, statement, _parameters, _context, _many):
            if WHO.get() == "event" and "FROM agent_runs" in statement and statement.rstrip().endswith("FOR UPDATE"):
                locked.set()
                await_only(asyncio.wait_for(go_on.wait(), LIMIT))

        async def send_event():
            WHO.set("event")
            return await answer(scene.send["run_event"])

        event.listen(engine.sync_engine, "after_cursor_execute", after)
        run_event = asyncio.create_task(send_event())
        await asyncio.wait_for(locked.wait(), LIMIT)
        report = asyncio.create_task(answer(scene.send["report"]))
        await until_waiting(engine.url, 1)
        dispatch = asyncio.create_task(answer(scene.send["dispatch"]))
        await until_waiting(engine.url, 2)
        go_on.set()
        assert await asyncio.gather(run_event, report, dispatch) == [200, 200, (409, "agent_state_conflict")]


@postgresql
async def test_a_report_for_a_task_that_moves_while_it_waits(world):
    async with world() as scene, scene.races.database() as engine:
        first, second = scene.scene.iterations
        mover, other = RawTransaction(engine.url), RawTransaction(engine.url)
        try:
            await mover.execute(f"SELECT id FROM iterations WHERE id IN ({first}, {second}) ORDER BY id FOR UPDATE")
            await mover.execute(f"UPDATE tasks SET iteration_id = {second}, version = version + 1 WHERE id = {scene.scene.task}")
            report = asyncio.create_task(answer(scene.send["report"]))
            await until_waiting(engine.url, 1)
            next_command = asyncio.create_task(other.execute(f"SELECT id FROM iterations WHERE id = {second} FOR UPDATE"))
            await until_waiting(engine.url, 2)
            mover.commit()
            await next_command
            # The report found the task in its new place and waits for that iteration, without the task.
            await until_waiting(engine.url, 1)
            await other.execute(f"SELECT id FROM tasks WHERE id = {scene.scene.task} FOR UPDATE")
            other.commit()
            assert await report == 200
            assert (await scene.races.saved())["usage"] == [("first", 1, second, scene.scene.project)]
        finally:
            mover.close()
            other.close()


@postgresql
async def test_a_correction_after_the_task_moved_waits_without_holding_an_iteration(world):
    async with world() as scene:
        first, second = scene.scene.iterations
        sent = await scene.send["report"]()
        assert sent.status_code == 200, sent.text
        async with scene.work.factory() as session:
            await session.execute(text(f"UPDATE tasks SET iteration_id = {second}, assignee_id = NULL WHERE id = {scene.scene.task}"))
            # The merged pull request also names a task that stayed in the first iteration.
            session.add(ExternalLink(entity_type="task", entity_id=scene.scene.other, provider="github", url=PULL,
                                     external_key="example/project#39", metadata_json={}))
            await session.commit()
        await scene.work.factory.kw["bind"].dispose()
        correct = scene.send["report_of"]("corrected", tokens=6, previous=sent.json()["digest"])
        both = [("first", 1, first, scene.scene.project), ("corrected", 2, first, scene.scene.project)]

        async with scene.races.database() as engine:
            other = RawTransaction(engine.url)
            try:
                await other.execute(f"SELECT id FROM iterations WHERE id = {first} FOR UPDATE")
                corrected = asyncio.create_task(answer(correct))
                await until_waiting(engine.url, 1)
                await other.execute(f"SELECT id FROM iterations WHERE id = {second} FOR UPDATE")
                await other.execute(f"SELECT id FROM tasks WHERE id = {scene.scene.task} FOR UPDATE")
                other.commit()
                assert await corrected == 200
                assert (await scene.races.saved())["usage"] == both
            finally:
                other.close()
        merged = scene.send["merged_webhook"]
        for one, two in ((merged, correct), (correct, merged)):
            for hold in await scene.races.holds(one):
                *answers, saved = await scene.races.race(one, two, hold)
                assert (answers, saved["usage"]) == ([200, 200], both), hold


def test_a_round_waits_for_its_first_row_only():
    """Every task and record iteration, and every row that can have been busy, 3 being no iteration of the round."""
    states = list(product((None, 1, 2), (None, 1, 2), (None, "task", 1, 2, 3)))
    assert len(states) == 45
    for task_iteration, record_iteration, busy in states:
        ordered = [row for row in (1, 2) if row in (task_iteration, record_iteration)] + ["task"]
        first = busy if busy in ordered else ordered[0]
        expected = [(first, False), *((row, True) for row in ordered if row != first)]
        assert plan_lock_round(task_iteration, record_iteration, busy) == expected, (task_iteration, record_iteration, busy)


async def change(scene, method, path, body):
    """A planning command of the operator for the task as it is now."""
    async with scene.work.factory() as session:
        version = (await session.get(Task, scene.scene.task)).version
        revisions = {str(row.id): row.revision for row in await session.execute(select(Iteration.id, Iteration.revision))}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        return await client.request(method, f"/api/tasks/{scene.scene.task}{path}", json={**body, "expected_version": version},
                                    headers={"X-Admin-API-Key": OPERATOR_KEY, "X-Expected-Revisions": json.dumps(revisions)})


async def moved_after_a_report(scene):
    """The first report is saved in the first iteration, then the task moves to the second. Returns the correction."""
    sent = await scene.send["report"]()
    assert sent.status_code == 200, sent.text
    assert await answer(lambda: change(scene, "POST", "/move", {"iteration_id": scene.scene.iterations[1]})) == 200
    await scene.work.factory.kw["bind"].dispose()
    return scene.send["report_of"]("corrected", tokens=6, previous=sent.json()["digest"])


def both_reports(scene):
    first, project = scene.scene.iterations[0], scene.scene.project
    return [("first", 1, first, project), ("corrected", 2, first, project)]


@postgresql
@pytest.mark.parametrize("place", ["first iteration", "backlog"])
async def test_a_correction_that_found_the_task_busy_and_then_needs_one_iteration(world, place):
    """The task leaves the second iteration while the correction holds nothing. It is then held at each later lock."""
    async with world("ended") as scene:
        correct, (first, _) = await moved_after_a_report(scene), scene.scene.iterations

        async def leave():
            if place == "backlog":
                return await change(scene, "POST", "/commands", {"action": "uncommit", "reason": "Later"})
            return await change(scene, "POST", "/move", {"iteration_id": first})

        async def brief():
            return await change(scene, "PUT", "/brief", {"brief": OTHER_BRIEF.model_dump(mode="json", exclude_unset=True)})

        async def race(second=None, hold=None):
            async with scene.races.database() as engine:
                async def iteration_then_task():
                    other = RawTransaction(engine.url)
                    try:
                        await other.execute(f"SELECT id FROM iterations WHERE id = {first} FOR UPDATE")
                        await other.execute(f"SELECT id FROM tasks WHERE id = {scene.scene.task} FOR UPDATE")
                        other.commit()
                    finally:
                        other.close()
                    return httpx.Response(200)

                async def meanwhile():
                    busy.commit()
                    return await leave()

                busy = RawTransaction(engine.url)
                try:
                    await busy.execute(f"SELECT id FROM tasks WHERE id = {scene.scene.task} FOR NO KEY UPDATE")
                    result = await stop_after_a_given_back_round(
                        engine, correct, meanwhile, iteration_then_task if second == "raw" else second, hold)
                finally:
                    busy.close()
                return *result, (await scene.races.saved())["usage"]

        answers, kinds, saved = await race()
        assert (answers, saved) == ([200], both_reports(scene)) and {"tasks", "iterations"} < set(kinds)
        for hold in range(1, len(kinds) + 1):
            answers, _, saved = await race("raw" if place == "backlog" else brief, hold)
            assert (answers, saved) == ([200, 200], both_reports(scene)), (hold, kinds[hold - 1])


@postgresql
async def test_a_correction_over_two_iterations_that_finds_the_task_busy(world):
    async with world("ended") as scene:
        correct = await moved_after_a_report(scene)
        async with scene.races.database() as engine:
            busy = RawTransaction(engine.url)
            try:
                await busy.execute(f"SELECT id FROM tasks WHERE id = {scene.scene.task} FOR NO KEY UPDATE")
                corrected = asyncio.create_task(answer(correct))
                await until_waiting(engine.url, 1)
                busy.commit()
                assert await corrected == 200
                assert (await scene.races.saved())["usage"] == both_reports(scene)
            finally:
                busy.close()


@postgresql
async def test_a_correction_for_a_backlog_task_beside_a_merge_that_also_names_a_later_task(world):
    async with world("ended") as scene:
        sent = await scene.send["report"]()
        assert sent.status_code == 200, sent.text
        assert await answer(lambda: change(scene, "POST", "/commands", {"action": "uncommit", "reason": "Later"})) == 200
        async with scene.work.factory() as session:
            later = Task(title="Stays", project_id=scene.scene.project, iteration_id=scene.scene.iterations[0],
                         status="planned", effort_hours=1)
            session.add(later)
            await session.flush()
            assert later.id > scene.scene.task
            session.add(ExternalLink(entity_type="task", entity_id=later.id, provider="github", url=PULL,
                                     external_key="example/project#39", metadata_json={}))
            await session.commit()
        await scene.work.factory.kw["bind"].dispose()
        correct = scene.send["report_of"]("corrected", tokens=6, previous=sent.json()["digest"])
        merged = scene.send["merged_webhook"]
        for one, two in ((merged, correct), (correct, merged)):
            for hold in await scene.races.holds(one):
                *answers, saved = await scene.races.race(one, two, hold)
                assert (answers, saved["usage"]) == ([200, 200], both_reports(scene)), hold


@postgresql
async def test_a_report_for_a_task_that_leaves_its_only_iteration_while_it_waits(world):
    async with world() as scene, scene.races.database() as engine:
        first, task = scene.scene.iterations[0], scene.scene.task
        mover, other = RawTransaction(engine.url), RawTransaction(engine.url)
        try:
            await mover.execute(f"SELECT id FROM iterations WHERE id = {first} FOR UPDATE")
            await mover.execute(f"UPDATE tasks SET iteration_id = NULL, assignee_id = NULL, version = version + 1 WHERE id = {task}")
            report = asyncio.create_task(answer(scene.send["report"]))
            await until_waiting(engine.url, 1)
            next_command = asyncio.create_task(other.execute(f"SELECT id FROM tasks WHERE id = {task} FOR NO KEY UPDATE"))
            await until_waiting(engine.url, 2)
            mover.commit()
            await next_command
            # The report waits for the task now, without the iteration that it no longer needs.
            await until_waiting(engine.url, 1)
            await other.execute(f"SELECT id FROM iterations WHERE id = {first} FOR UPDATE")
            other.commit()
            assert await report == 200
            assert (await scene.races.saved())["usage"] == [("first", 1, None, scene.scene.project)]
        finally:
            mover.close()
            other.close()


@postgresql
async def test_what_a_worker_sends_does_not_wait_for_a_plan_it_does_not_name(world):
    """A brief change is stopped with its locks. Nothing here waits for it, so everything answers meanwhile."""
    async with world() as scene:
        brief = {"expected_version": 1, "brief": OTHER_BRIEF.model_dump(mode="json", exclude_unset=True)}
        for table, task, names in (("planning_state", scene.scene.task, ["report", "progress"]),
                                   ("iterations", scene.scene.other, ["comment", "time", "progress", "run_event"])):
            async with scene.races.database() as engine:
                async with scene.work.factory() as session:
                    version = (await session.get(Task, task)).version
                locked, go_on = asyncio.Event(), asyncio.Event()

                def after(_connection, _cursor, statement, _parameters, _context, _many):
                    if WHO.get() == "brief" and statement.startswith(f"UPDATE {table}") and not locked.is_set():
                        locked.set()
                        await_only(asyncio.wait_for(go_on.wait(), LIMIT))

                async def change():
                    WHO.set("brief")
                    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
                        return await client.put(f"/api/tasks/{task}/brief", json={**brief, "expected_version": version},
                                                headers={"X-Admin-API-Key": OPERATOR_KEY})

                event.listen(engine.sync_engine, "after_cursor_execute", after)
                changed = asyncio.create_task(answer(change))
                await asyncio.wait_for(locked.wait(), LIMIT)
                for name in names:
                    sent = asyncio.create_task(answer(scene.send[name]))
                    while not sent.done() and not waiting(engine.url):
                        await asyncio.sleep(0.005)
                    assert sent.done(), (name, "waits for", table)
                    assert await sent in {200, 201}, name
                go_on.set()
                assert await changed == 200


@postgresql
@pytest.mark.parametrize("name", ["report", "progress"])
async def test_recording_that_an_agent_was_seen_holds_no_lock(world, monkeypatch, name):
    """The agent's next request comes when it was not seen for a while and its submission holds the task."""
    async with world() as scene, scene.races.database() as engine:
        locked, go_on = asyncio.Event(), asyncio.Event()

        def after(_connection, _cursor, statement, _parameters, _context, _many):
            if WHO.get() == "submit" and "FROM tasks" in statement and " FOR " in statement and not locked.is_set():
                locked.set()
                await_only(asyncio.wait_for(go_on.wait(), LIMIT))

        async def submit():
            WHO.set("submit")
            return await answer(scene.send["submit"])

        event.listen(engine.sync_engine, "after_cursor_execute", after)
        submitted = asyncio.create_task(submit())
        await asyncio.wait_for(locked.wait(), LIMIT)
        clock, long_ago = RawTransaction(engine.url), (utc_now() - timedelta(days=2)).isoformat()
        await clock.execute(f"UPDATE agent_actors SET last_seen_at = '{long_ago}' WHERE id = {scene.scene.worker}")
        clock.commit()
        clock.close()
        late = asyncio.create_task(answer(scene.send[name]))
        await until_waiting(engine.url, 1)
        go_on.set()
        assert await submitted == 200
        assert await late == (200 if name == "report" else (
            409, "Claim fence is missing, stale, expired, or owned by another actor."))
        async with scene.work.factory() as session:
            assert utc_now() - (await session.get(AgentActor, scene.scene.worker)).last_seen_at < timedelta(days=1)


async def held_after_its_lock(engine, send, table, probe):
    """Stop a request right after its first locking read of ``table`` and try ``probe`` on another connection."""
    locked, go_on = asyncio.Event(), asyncio.Event()

    def after(_connection, _cursor, statement, _parameters, _context, _many):
        if (WHO.get() == "stopped" and not locked.is_set() and LOCKING_READ.match(statement)
                and re.search(rf"\bFROM {table}\b", statement)):
            locked.set()
            await_only(asyncio.wait_for(go_on.wait(), LIMIT))

    async def stopped():
        WHO.set("stopped")
        return await answer(send)

    event.listen(engine.sync_engine, "after_cursor_execute", after)
    request = asyncio.create_task(stopped())
    other = RawTransaction(engine.url)
    try:
        await asyncio.wait_for(locked.wait(), LIMIT)
        await other.execute(probe)
        granted = True
    except psycopg.errors.LockNotAvailable:
        granted = False
    finally:
        other.close()
        go_on.set()
    return granted, await request


@postgresql
@pytest.mark.parametrize("name", ["run end", "first session", "further session"])
async def test_a_command_that_locks_a_run_came_to_the_table_first(world, name):
    """A dispatch locks the whole table against writers, so it must not get it while this command holds a run."""
    async with world() as scene:
        async with scene.work.factory() as session:
            keeper = AgentActor(name="keeper", display_name="Keeper", api_key_hash=hash_api_key("keeper-key"),
                                role="orchestrator", enabled=True, scopes='["runs:write", "admin"]')
            session.add(keeper)
            await session.flush()
            known = Principal(kind="agent", display_name="Keeper", agent_actor_id=keeper.id)
            session.add(known)
            await session.flush()
            session.add_all([ProjectMembership(principal_id=known.id, project_id=scene.scene.project, role="manager"),
                             WorkspaceMembership(principal_id=known.id, role="member")])
            if name == "run end":
                # The older run end is for runs that began without an assignment.
                await session.execute(update(AgentRun).where(AgentRun.id == scene.scene.run).values(assignment_id=None))
            if name == "first session":
                await session.execute(update(AgentRun).where(AgentRun.id == scene.scene.run)
                                      .values(harness_kind=None, harness_session_id=None))
            await session.commit()
        await scene.work.factory.kw["bind"].dispose()

        async def end():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
                return await client.post(f"/api/agent/runs/{scene.scene.run}/finish", json={"status": "succeeded"},
                                         headers={"X-Agent-API-Key": "keeper-key"})
        async with scene.races.database() as engine:
            granted, answered = await held_after_its_lock(
                engine, end if name == "run end" else scene.send["session"], "agent_runs",
                "LOCK TABLE agent_runs IN SHARE ROW EXCLUSIVE MODE NOWAIT")
            assert (granted, answered) == (False, 200)


@postgresql
async def test_a_planning_command_lets_others_keep_a_profile_of_the_team_too(world):
    async with world("team") as scene:
        async with scene.races.database() as engine:
            assert await held_after_its_lock(
                engine, scene.send["assign"], "team_member_profiles",
                f"SELECT id FROM team_member_profiles WHERE id = {scene.scene.reviewer_profile} FOR SHARE NOWAIT",
            ) == (True, 200)


@postgresql
@pytest.mark.parametrize("kind", ["projects", "initiatives"])
async def test_mapping_a_team_lets_new_rows_name_the_scope(world, kind):
    async with world() as scene:
        async with scene.work.factory() as session:
            scope = Project(name="Apart") if kind == "projects" else Initiative(name="Apart")
            team = OperatingTeam(name="Everyone")
            session.add_all([scope, team])
            await session.flush()
            session.add(OperatingTeamMember(team_id=team.id, agent_id=scene.scene.reviewer))
            await session.commit()
            scope_id, team_id = scope.id, team.id
        await scene.work.factory.kw["bind"].dispose()

        async def send(**approval):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
                return await client.post("/api/operating-teams/transition", json={kind: {scope_id: team_id}, **approval},
                                         headers={"X-Admin-API-Key": OPERATOR_KEY})

        async with scene.races.database() as engine:
            preview = await send()
            assert preview.status_code == 200, preview.text
            approval = {"dry_run": False, "expected_digest": preview.json()["digest"]}
            assert await held_after_its_lock(
                engine, lambda: send(**approval), kind, f"SELECT id FROM {kind} WHERE id = {scope_id} FOR KEY SHARE NOWAIT",
            ) == (True, 200)


@databases
async def test_a_refused_report_keeps_only_that_its_agent_came(world):
    """The first contact of an agent is saved on its own: when it was seen, and the principal that the refusal names."""
    async with world() as scene, scene.races.database():
        async def rows():
            async with scene.work.factory() as session:
                return {table: await session.scalar(text(f"SELECT count(*) FROM {table}")) for table in Base.metadata.tables}

        async with scene.work.factory() as session:
            session.add(AgentActor(name="newcomer", display_name="Newcomer", api_key_hash=hash_api_key("new-key"),
                                   role="worker", enabled=True, scopes='["runs:write"]'))
            await session.commit()
        before = await rows()
        assert await answer(scene.send["report_of"]("other", by="new-key")) == (404, "agent_resource_not_found")
        assert await rows() == {**before, "principals": before["principals"] + 1}
        async with scene.work.factory() as session:
            assert await session.scalar(select(AgentActor.last_seen_at).where(AgentActor.name == "newcomer")) is not None


@databases
@pytest.mark.parametrize("place,name", [("iteration", "delete_iteration"), ("ended_backlog", "delete_task")])
async def test_a_deletion_leaves_the_run_without_its_task(world, place, name):
    async with world(place) as scene, scene.races.database():
        assert await answer(scene.send[name]) == 200
        async with scene.work.factory() as session:
            assert (await session.execute(text(f"SELECT task_id FROM agent_runs WHERE id = {scene.scene.run}"))).all() == [(None,)]
            assert await session.get(Task, scene.scene.task) is None


@databases
async def test_a_report_sent_again_is_counted_once(world):
    async with world() as scene, scene.races.database():
        sent = await asyncio.gather(*(scene.send["report"]() for _ in range(5)))
        assert [response.status_code for response in sent] == [200] * 5
        assert await answer(scene.send["submit"]) == 200
        again = await scene.send["report"]()
        assert len({response.json()["id"] for response in [*sent, again]}) == 1
        assert await answer(scene.send["report_of"]("first", tokens=6)) == (409, "agent_state_conflict")
        assert len((await scene.races.saved())["usage"]) == 1
