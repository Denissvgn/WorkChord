"""The advisory commands on WorkChord's own routes, and the formal review that follows them."""

import asyncio
from datetime import timedelta
from functools import partial
import json
from types import SimpleNamespace

import httpx
import pytest

from app.cli import iteration_publish
from app.config import get_settings
from app.main import app
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.task import Task
from app.schemas.task import TaskCreate
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.services import agent_service, agent_work_service, work_metrics
from app.services.task_service import TaskService
from app.utils import time
from tests.support.advisory import ADMIN, Delivery, finding
from tests.test_agent_discovery_report import NOW, frozen_working_day  # noqa: F401
from tests.test_agent_team_setup_qualification import provision_ready_topology
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_iteration_review import HEAD, command_headers, delivery, submitted_delivery  # noqa: F401


MODEL = "runtime-verification-advanced"
PLAN = {"required_tools": [], "required_skills": {}}


@pytest.fixture
async def live(delivery_store, frozen_working_day, monkeypatch, tmp_path, deployed_agent_skill_release):  # noqa: F811
    """A worker with a live claim, a frozen candidate, and every request answered by the application."""
    factory, scenario, _ = delivery_store
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN)
    get_settings.cache_clear()
    moment = {"now": NOW}
    for module in (agent_service, agent_work_service, work_metrics, time):
        monkeypatch.setattr(module, "utc_now", lambda: moment["now"])
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as api:
        async with factory() as db:
            operator = Principal(kind="system", display_name="Coordinator reads")
            db.add(operator)
            await db.flush()
            db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
            team = await provision_ready_topology(db)
            specs = [*team.manifest.workers[:2], team.manifest.verifiers[0]]
            first, second, reviewer = (team.actors[spec.actor_key] for spec in specs)
            keys = {name: team.sink.keys[spec.actor_key] for name, spec in zip(
                ("pm", "worker", "next", "reviewer"), (team.manifest.controller, *specs), strict=True)}
            row = await TaskService(db).create(scenario.iterations[0], TaskCreate(
                project_id=scenario.projects[0], title="Bounded deliverable", effort_hours=2, tags=["agent", "cap:backend-python"],
                brief=TaskBrief(goal="Deliver result", scope="One result", verification="Inspect", acceptance_criteria=[
                    BriefCriterion(id="limits", text="Correct result")])))
            row.start_date, row.end_date = frozen_working_day, frozen_working_day + timedelta(days=1)
            await db.commit()
            task_id, version = row.id, row.version

        async def send(key, method, path, body=None, operation="read"):
            return await api.request(method, f"/api{path}", json=body, headers=command_headers(keys[key], operation))

        async def begin(key, spec, assignment):
            queue = (await send(key, "GET", "/agent/me/work")).json()
            begun = await send(key, "POST", "/agent/me/work/begin", {
                "assignment_id": assignment, "queue_revision": queue["queue_revision"], "lease_seconds": 60,
                "model": f"runtime-{spec.default_model_binding_key}"}, f"begin-{assignment}")
            assert begun.status_code == 200, begun.text
            return begun.json()

        issued = await send("pm", "POST", "/agent/assignments", {
            "actor_id": first.id, "task_id": task_id, "purpose": "execution", "reviewer_profile_id": reviewer.profile_id,
            "expected_task_version": version}, "dispatch")
        assert issued.status_code == 201, issued.text
        begun = await begin("worker", specs[0], issued.json()["id"])

        candidate = Delivery(tmp_path, monkeypatch)
        candidate.origin = "http://test/api"
        fixture = SimpleNamespace(candidate=candidate, keys=keys, send=send, begin=begin, begun=begun, task_id=task_id, factory=factory,
                                  specs=specs, first=first, second=second, reviewer=reviewer, moment=moment, lose=None, posts=[])
        loop = asyncio.get_running_loop()

        async def dispatch(request):
            response = await api.request(request.method, str(request.url), headers=request.headers, content=request.read())
            if request.method == "POST":
                fixture.posts.append(request.url.path)
                if fixture.lose:
                    fixture.lose = None
                    assert response.status_code == 200, response.text
                    raise httpx.ReadTimeout("Lost reply after commit", request=request)
            return httpx.Response(response.status_code, content=response.content)

        def answered(request):
            return asyncio.run_coroutine_threadsafe(dispatch(request), loop).result(timeout=30)

        # ``Delivery`` patched the client for its stand-in; these tests talk to the application.
        monkeypatch.setattr(httpx, "Client", partial(httpx.Client.func, transport=httpx.MockTransport(answered)))
        monkeypatch.setattr(candidate, "cli", lambda arguments, key=ADMIN: _command(candidate, monkeypatch, arguments, key))

        async def step(call, *arguments, **options):
            return await asyncio.to_thread(partial(getattr(candidate, call), *arguments, **options))

        async def ask(code=0):
            arguments = candidate.request_arguments(**PLAN)
            arguments[arguments.index("--task-id") + 1] = task_id
            assert await asyncio.to_thread(candidate.cli, arguments) == code

        async def task():
            async with factory() as db:
                row = await db.get(Task, task_id)
                return row.status, row.version, row.accepted_at, row.claimed_by

        async def events():
            page = await api.get(f"/api/tasks/{task_id}/timeline/page", params={"limit": 100}, headers={"X-Admin-API-Key": ADMIN})
            return [item for item in page.json()["items"][::-1] if item["title"] == "agent.checkpoint"]

        fixture.step, fixture.ask, fixture.task, fixture.events = step, ask, task, events
        fixture.reply = partial(step, "reply", key=keys["reviewer"], observed_model=MODEL)
        fixture.note = partial(step, "note", keys["worker"])
        yield fixture


def _command(candidate, monkeypatch, arguments, key):
    with monkeypatch.context() as patch:
        for name in ("WORKCHORD_BASE_URL", "AGENT_API_KEY"):
            patch.delenv(name, raising=False)
        for name, value in candidate.environment(key, candidate.origin).items():
            patch.setenv(name, value)
        return iteration_publish.main([str(argument) for argument in arguments])


async def test_an_advisory_is_noted_and_moves_nothing(live):
    before = await live.task()
    await live.ask()
    assert live.candidate.record()["rounds"][0]["eligible"] == [live.reviewer.id]
    await live.reply()
    await live.step("accept")
    await live.step("gate", 2)
    await live.note()
    await live.step("gate")
    assert await live.task() == before and before[0] == "active"
    assert [(row["actor_id"], row["payload"]["advisory"]["part"]) for row in await live.events()] == [
        (live.first.id, "question"), (live.first.id, "answer")]
    task_id, version = live.task_id, before[1]
    for key in ("pm", "worker", "next", "reviewer"):
        assigned = await live.send(key, "POST", "/agent/assignments", {
            "actor_id": live.reviewer.id, "task_id": task_id, "purpose": "verification", "expected_task_version": version,
            "reviewer_profile_id": live.reviewer.profile_id}, f"verify-{key}")
        verdict = await live.send(key, "POST", "/agent/me/reviews/verdict", {
            "assignment_id": live.begun["assignment"]["id"], "expected_task_version": version, "verdict": "pass",
            "observed_model": MODEL, "evidence": live.candidate.record()["rounds"][0]["answers"][0]}, f"verdict-{key}")
        closed = await live.send(key, "PUT", f"/tasks/{task_id}/status", {"status": "closed"}, f"close-{key}")
        assert assigned.status_code == (409 if key == "pm" else 403), assigned.text
        assert verdict.status_code == 403 and closed.status_code == 403, (verdict.text, closed.text)
    assert await live.task() == before


async def test_a_lost_reply_and_an_ended_lease_leave_one_event_each(live, capsys):
    await live.ask()
    live.lose = True
    await live.note(code=2)
    await live.note()
    assert len(await live.events()) == 1
    live.moment["now"] += timedelta(minutes=5)
    await live.note()
    await live.reply(findings=[finding()])
    await live.step("accept")
    kept = live.candidate.record()
    await live.note(code=2)
    assert "the PM must recover the assignment" in capsys.readouterr().err
    status, version, _, _ = await live.task()
    begun = live.begun
    requeued = await live.send("pm", "POST", f"/agent/recovery/{live.task_id}/requeue", {
        "actor_id": live.second.id, "expected_task_version": version, "expected_claim_generation": begun["claim_generation"],
        "expected_live_assignment_ids": [begun["assignment"]["id"]], "expected_running_run_ids": [begun["run"]["id"]],
        "reason": "The first attempt ended", "queue_rank": 1}, "requeue")
    assert requeued.status_code == 200, requeued.text
    await live.note(code=2)
    assert "no longer holds the task's assignment" in capsys.readouterr().err and live.candidate.record() == kept
    await live.begin("next", live.specs[1], requeued.json()["assignment"]["id"])
    for _ in range(2):
        await live.step("note", live.keys["next"])
    events = await live.events()
    assert [(row["actor_id"], row["payload"]["advisory"]["part"]) for row in events] == [
        (live.first.id, "question"), (live.second.id, "answer")]
    # The question, the answer refused for the ended lease, and the answer.
    assert len([path for path in live.posts if path.endswith("/events")]) == 3


async def test_whatever_is_accepted_fits_the_event(live, capsys):
    async def goal(length):
        async with live.factory() as db:
            row = await db.get(Task, live.task_id)
            brief = {**row.brief, "goal": "g" * min(length, 8000), "scope": "s" * min(max(length - 8000, 0), 12000),
                     "exclusions": "e" * max(length - 20000, 0)}
            row.brief = brief
            await db.commit()

    refused, accepted = 32_768, 20_000
    while refused - accepted > 1:
        middle = (refused + accepted) // 2
        await goal(middle)
        live.candidate.journal.unlink(missing_ok=True)
        arguments = live.candidate.request_arguments(**PLAN)
        arguments[arguments.index("--task-id") + 1] = live.task_id
        if await asyncio.to_thread(live.candidate.cli, arguments):
            assert "Shorten the brief" in capsys.readouterr().err and not live.candidate.journal.exists()
            refused = middle
        else:
            accepted = middle
    await goal(accepted)
    await live.ask()
    refused, accepted = 32_768, 20_000
    answer = live.candidate.reviews / "first.json"
    while refused - accepted > 1:
        middle = (refused + accepted) // 2
        answer.unlink(missing_ok=True)
        arguments = live.candidate.answer_arguments(findings=[finding(observed="é" * (middle // 2) + "o" * (middle % 2))],
                                                    observed_model=MODEL)
        if await asyncio.to_thread(live.candidate.cli, arguments, live.keys["reviewer"]):
            assert "Shorten the assessment" in capsys.readouterr().err and not answer.exists()
            refused = middle
        else:
            accepted = middle
    answer.unlink(missing_ok=True)
    await live.reply(findings=[finding(observed="é" * (accepted // 2) + "o" * (accepted % 2))])
    await live.step("accept")
    await live.note()
    assert [row["payload"]["advisory"]["part"] for row in await live.events()] == ["question", "answer"]


async def test_a_brief_with_a_credential_is_not_asked_about(live, capsys):
    async with live.factory() as db:
        row = await db.get(Task, live.task_id)
        row.brief = {**row.brief, "goal": "Open postgresql://operator:hidden@db/app"}
        await db.commit()
    await live.ask(2)
    error = capsys.readouterr().err
    assert "Credential-shaped value is forbidden at packet.goal" in error and "hidden" not in error
    assert not live.candidate.journal.exists() and not live.candidate.packet.exists()


async def test_a_delivery_does_not_wait_for_an_advisory(live, capsys):
    await live.ask()
    await live.reply(findings=[finding()])
    begun, spec = live.begun, live.specs[0]
    fence = {"assignment_id": begun["assignment"]["id"], "run_id": begun["run"]["id"], "claim_id": begun["claim_id"],
             "claim_generation": begun["claim_generation"]}
    with iteration_publish._journal_lock(live.candidate.journal):
        renewed = await live.send("worker", "POST", "/agent/me/work/renew", {
            **fence, "expected_task_version": begun["task"]["version"], "lease_seconds": 120}, "renew")
        assert renewed.status_code == 200, renewed.text
        head = f"https://github.com/acme/demo/commit/{live.candidate.head}"
        submitted = await live.send("worker", "POST", "/agent/me/work/submit", {
            **fence, "expected_task_version": renewed.json()["task"]["version"], "summary": "Delivered", "commit_url": head,
            "commit_urls": [head], "pr_url": "https://github.com/acme/demo/pull/7", "evidence": {"checks": ["passed"]},
            "observed_model": f"runtime-{spec.default_model_binding_key}", "criterion_progress": [
                {"criterion_id": "limits", "criterion_revision": 1, "state": "completed", "evidence": "Inspected"}]}, "submit")
        assert submitted.status_code == 200, submitted.text
    assert (await live.task())[0] == "resolved"
    await live.step("accept")
    kept = live.candidate.record()
    assert kept["rounds"][0]["answers"][0]["counted"]
    await live.note(code=2)
    error = capsys.readouterr().err
    assert "no longer holds the task's assignment" in error and "Next owner: pm" in error
    assert live.candidate.record() == kept and not await live.events()


# -- the formal review ------------------------------------------------------------------------------


def clear_journal(path, head):
    answer = {"kind": "workchord-advisory-v1", "part": "answer", "packet_sha256": "0" * 64, "answered_at": NOW.isoformat(),
              "reviewer": {"actor_id": 8, "profile_id": 28, "harness": {"kind": "codex", "session_id": None}},
              "assessment": {"observed_model": MODEL, "checked": "Everything", "findings": [], "earlier_findings": [],
                             "missing_evidence": []}}
    path.write_text(json.dumps({
        "kind": "workchord-advisory-v1", "part": "journal", "instance": "http://test/api", "repository": "acme/delivery", "task_id": 1,
        "failed_checks": [], "refusals": [], "rounds": [{
            "number": 1, "candidate": {"head": head, "base_head": "b" * 40}, "asked_at": NOW.isoformat(), "eligible": [8],
            "not_eligible": [], "packet": {"kind": "workchord-advisory-v1", "part": "packet", "earlier_findings": []},
            "answers": [{"answer": answer, "accepted_at": NOW.isoformat(), "counted": True, "reason": None}], "proceeding": []}]}))
    return path, answer


@pytest.mark.parametrize("advised", [HEAD, "9" * 40])
async def test_the_formal_review_still_covers_every_criterion_at_the_published_head(delivery, tmp_path, advised, capsys):  # noqa: F811
    path, _ = clear_journal(tmp_path / "advisory.json", advised)
    before = path.read_bytes()
    packet = delivery.packet
    for fault, reason in (("criterion", "a finding for every current criterion revision"), ("head", "candidate revision")):
        changed = json.loads(json.dumps(packet))
        if fault == "criterion":
            changed["verdict"]["evidence"]["criteria"] = []
        else:
            changed["candidate"]["head"] = "8" * 40
        delivery.assessment.write_text(json.dumps(changed))
        assert await delivery.run(assess=True) == 2
        assert reason in capsys.readouterr().err and not delivery.posts and not delivery.path.exists()
    delivery.assessment.write_text(json.dumps(packet))
    assert await delivery.run(assess=True) == 2
    await delivery.merge()
    assert await delivery.renew() == 0
    assert await delivery.run() == 2 and await delivery.status() == 0
    assert delivery.record()["outcome"] == "accepted" and path.read_bytes() == before


async def test_the_files_of_an_advisory_are_no_review_and_no_submission(delivery, tmp_path, capsys):  # noqa: F811
    from app.cli.iteration_ci import Hold
    from app.cli.iteration_supervisor import _independent_review

    journal, answer = clear_journal(tmp_path / "advisory.json", HEAD)
    files = {"journal": journal}
    for name, value in (("answer", answer), ("packet", json.loads(journal.read_text())["rounds"][0]["packet"])):
        files[name] = tmp_path / f"advisory-{name}.json"
        files[name].write_text(json.dumps(value))
    saved = {path: path.read_bytes() for path in (*files.values(), delivery.journal)}
    submission = json.loads(delivery.journal.read_text())
    unused = tmp_path / "unused.json"
    for path in files.values():
        for command in (["review", "--journal", path, "--review-journal", unused], ["resume", "--journal", path],
                        ["status", "--journal", path], ["review", "--journal", delivery.journal, "--review-journal", unused,
                                                        "--assessment", path, "--authorize-verdict"]):
            code = await asyncio.to_thread(iteration_publish.main, [str(part) for part in command])
            assert code == 2, (command, capsys.readouterr())
            if unused.exists():
                assert "assessment" not in json.loads(unused.read_text())
                unused.unlink()
        with pytest.raises(Hold, match="lacks a passing pre-merge assessment"):
            _independent_review({"review_journal": str(path)}, submission, tmp_path / "authorization.json", None)
    assert not delivery.posts and saved == {path: path.read_bytes() for path in saved}
