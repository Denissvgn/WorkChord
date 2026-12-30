"""Resume saved work on the real application, on SQLite and PostgreSQL."""

from datetime import date, timedelta
import json

import httpx
import pytest
from sqlalchemy import delete, select, update

from app.cli.iteration_ci import digest
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentRun, AgentTaskAssignment
from app.models.external_link import ExternalLink
from app.models.identity import Principal
from app.models.iteration import Iteration
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.models.project import Project
from app.models.task import Task, TaskDependency
from app.models.task_brief import TaskReviewRecord
from app.services.review_provenance import prospective_review_history
from app.utils.time import utc_now
from tests.support.live_saved_work import KIND, REPO, SKILL, URL, live_world
from tests.support.saved_work import said
from tests.test_iteration_publish import qualification_store  # noqa: F401
from tests.test_iteration_release import git
from tests.test_pm_harnesses_and_ownership import DATABASES
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

pytestmark = [pytest.mark.usefixtures("deployed_agent_skill_release"), pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)]
ALL = ["requeue", "routing-assessment", "routing-preview"]


@pytest.fixture
async def world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys):  # noqa: F811
    async with live_world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys) as world:
        yield world


async def recorded(world, row):
    """Each value of a row next to the record that it names."""
    assignment, = [found for found in await world.assignments() if found["id"] == row["assignment_id"]]
    requeue = (await world.history("agent.recovery_requeued"))[-1]["payload"]
    assert await world.reason(assignment["id"]) == requeue["reason"] and requeue["assignment_id"] == assignment["id"]
    assert requeue["retained_work"]["run_id"] == row["saved"]["run_id"] and requeue["retained_work"]["evidence_revision"] == row["saved"]["commit"]
    assert git(world.checkout, "cat-file", "-t", row["saved"]["commit"]) == "commit"
    previews = [event["payload"] for event in await world.history("agent.routing.preview_recorded") if event["payload"]["purpose"] == "execution"
                and event["payload"]["task_version"] == requeue["task_version"]]
    assert [event["routing_preview_digest"] for event in previews] == [row["preview"]]
    assert not list((world.root / "first" / "state").rglob("*.json"))
    return assignment, requeue


# -- whose branch it is -----------------------------------------------------------------------------------------------


async def test_another_tasks_branch_and_draft_stay_as_they_are(world):
    """The attempt never pushed. Another branch ends at the saved commit and is at the remote with its own draft."""
    run, saved = await world.save()
    git(world.checkout, "branch", "other-task", saved)
    world.publish("other-task")
    draft = dict(world.github.open("other-task", number=9))
    row = await world.step()
    assert said(row) == ("reconcile_pull_request", "pm") and "proposal" not in row
    assert "work (not linked" in row["blocker"] and f"other-task (not linked, here at the commit, at {saved} at the remote" in row["blocker"]
    assert "pull request 9 is a draft" in row["blocker"]
    await world.by_hand("POST", f"/tasks/{world.task_id}/external-links/github", {"url": f"{URL}/tree/work"})
    assert said(await world.step()) == ("refresh_assessment", "pm")
    await world.assess()
    row = await world.step()
    assert said(row) == ("authorize_recovery", "pm") and (row["proposal"]["branch"], row["proposal"]["pull_request"]) == (None, None)
    assert "other-task (not linked" in row["branch_note"]
    row = await world.step(*await world.decide())
    assert said(row) == ("begin_attempt", "worker") and "on no remote branch." in await world.reason(row["assignment_id"])
    begun = await world.begin()
    world.move_target("landed.md", "landed-too.md")
    git(world.tree, "merge", "-q", "--no-edit", "main")
    held, journal = await world.publish_run(begun, world.tree)
    assert "Worker fulfillment verified" in str(held), held
    assert [argv[-1] for argv in world.github.pushes] == ["work:refs/heads/work"] and [pull["number"] for pull in world.github.pulls] == [9, 71]
    new = await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}")
    assert (new["status"], new["pr_url"]) == ("succeeded", f"{URL}/pull/71") and journal["pr"]["number"] == 71
    assert world.github.ref("other-task") == saved and world.github.pulls[0] == draft


async def test_a_draft_of_a_subtask_in_another_iteration_is_known(world):
    """The project's own task list shows what other tasks link, at any depth and in any iteration."""
    _, saved = await world.save()
    git(world.checkout, "branch", "-m", "work", "other-task")
    world.publish("other-task")
    world.github.open("other-task", number=9)
    row = await world.step()
    assert (row["proposal"]["branch"], row["proposal"]["pull_request"]) == ("other-task", 9) and "Only Git names other-task" in row["branch_note"]
    async with world.factory() as db:
        calendar = (await db.get(Iteration, world.iteration)).calendar_id
    later, = await world.add(Iteration(name="Later", project_id=world.project, calendar_id=calendar, start_date=date(2090, 1, 1),
                                       end_date=date(2090, 2, 1)))
    facts = {"status": "planned", "project_id": world.project, "iteration_id": later}
    parent, = await world.add(Task(title="Guides", **facts))
    child, = await world.add(Task(title="Next guide", parent_id=parent, **facts))
    await world.call("admin", "POST", f"/tasks/{child}/external-links/github", {"url": f"{URL}/pull/9"})
    row = await world.step()
    assert said(row) == ("reconcile_pull_request", "pm") and f"links it to task {child}" in row["blocker"]


async def test_a_decision_that_is_no_longer_authorized_writes_nothing(world):
    await world.save()
    option, path = await world.decide()
    world.lose("routing-assessment", committed=False)
    assert said(await world.step(option, path)) == ("retry_readback", "coordinator")
    first = path.read_text()
    path.write_text(json.dumps({**json.loads(first), "authorized": False}))
    row = await world.step(option, path)
    assert said(row) == ("refresh_assessment", "pm") and row["decision"] == "changed" and world.sent() == []
    path.write_text(first)
    row = await world.step(option, path)
    assert said(row) == ("begin_attempt", "worker") and world.sent() == ALL[1:]


async def test_a_decision_for_a_task_that_does_not_exist_is_dropped(world):
    await world.save()
    option, path = await world.decide()
    path.write_text(json.dumps({**json.loads(path.read_text()), "task_id": 999_999}))
    _, result, row = await world.deliver(option, path)
    other, = (row for row in result["retained"] if row["task_id"] == 999_999)
    assert said(other) == ("drop_decision", "pm") and "999999" in other["blocker"] and said(row) == ("authorize_recovery", "pm")


# -- one attempt from the saved commit to its acceptance -------------------------------------------------------------


async def test_a_decision_resumes_the_attempt_once(world):
    run, head = await world.save()
    code, _, row = await world.deliver()
    assert code == 2 and said(row) == ("authorize_recovery", "pm") and world.sent() == []
    assert (row["proposal"]["commit"], row["proposal"]["run_id"]) == (head, run)
    decision = await world.decide(reason="Закончить «как есть» " + "я" * 1900)
    before = await world.call("admin", "GET", f"/agent/runs/{run}")
    row = await world.step(*decision)
    assert said(row) == ("begin_attempt", "worker") and world.sent() == ALL
    assignment, _ = await recorded(world, row)
    assert (assignment["state"], assignment["queue_class"], assignment["actor_id"]) == ("queued", "recovery", world.actors["worker"].id)
    assert (await world.reason(row["assignment_id"])).split("\n", 1)[1] == json.loads(decision[1].read_text())["reason"]
    again = await world.step(*decision)
    assert said(again) == said(row) and again["preview"] == row["preview"] and world.sent() == []
    assert await world.call("admin", "GET", f"/agent/runs/{run}") == before


async def test_both_runs_stay_visible_until_the_acceptance(world):
    """The target moves, another task waits for this one, and the new attempt delivers through `run`."""
    await world.change(Iteration, world.iteration, require_merged_prerequisites=True, prerequisite_repository=REPO, prerequisite_branch="main")
    follower, = await world.add(Task(title="Use the guide", status="planned", project_id=world.project, iteration_id=world.iteration))
    await world.add(TaskDependency(task_id=follower, depends_on_id=world.task_id))

    async def waits():
        edge, = await world.call("admin", "GET", f"/tasks/{follower}/delivery-dependencies")
        return not edge["ready"]

    run, saved = await world.save(listed=False)
    first = await world.call("admin", "GET", f"/agent/runs/{run}")
    world.move_target()
    row = await world.step(*await world.decide())
    assert said(row) == ("begin_attempt", "worker") and row["target"] == "moved" and row["saved"]["commit"] == saved
    begun = await world.begin()
    git(world.tree, "merge", "-q", "--no-edit", "main")
    candidate = git(world.tree, "rev-parse", "HEAD")
    world.show_commits(saved, candidate)
    held, journal = await world.publish_run(begun, world.tree)
    assert "Worker fulfillment verified" in str(held), held
    assert journal["head"] == candidate
    assert journal["supervisor"]["resumed_from"] == {"run_id": run, "commit": saved, "branch": None}
    receipt = json.loads((world.root / f"run-{begun['run']['id']}" / "receipt.json").read_text())
    assert receipt["revision"] == candidate and journal["ci_receipt_sha256"] == digest(receipt)
    assert await waits()
    await world.ask_review()
    approval = (await world.judge())["merge_approval"]
    assert await waits()
    closed = await world.close(approval)
    assert closed["task"]["status"] == "closed" and closed["task"]["is_accepted"] and not await waits()
    titles = [(event["title"], event["payload"].get("purpose")) for event in await world.history()]
    order = [("agent.recovery_requeued", None), ("agent.routing.preview_recorded", "execution"), ("agent.work_began", None),
             ("agent.work_submitted", None), ("agent.routing.preview_recorded", "verification"), ("agent.verification_approval", None),
             ("agent.verification_verdict", None)]
    start = titles.index(order[0])
    places = [start + titles[start:].index(step) for step in order]
    assert places == sorted(places)
    # The record of the ended attempt is the one from before.
    assert await world.call("admin", "GET", f"/agent/runs/{run}") == first and first["status"] == "canceled"
    assert (await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}"))["commit_url"] == f"{URL}/commit/{candidate}"
    assert {event["payload"]["run_id"] for event in await world.history("agent.work_began")} == {run, begun["run"]["id"]}


@pytest.mark.parametrize("name,path", [("verdict", "verdict"), ("closure", "merge-close")])
async def test_a_lost_answer_of_the_reviewer_repeats_nothing(world, name, path):
    _, head = await world.save()
    decision = await world.decide()
    await world.step(*decision)
    world.show_commits(head)
    await world.submit(await world.begin(), head)
    await world.ask_review()
    verdict = await world.judge()
    if name == "closure":
        await world.close(verdict["merge_approval"])
    row = await world.step(*decision)
    assert said(row) == (("complete_acceptance", "coordinator") if name == "verdict" else (None, None)) and world.sent() == []
    # The reviewer repeats the step whose answer it did not get.
    headers = {"X-Agent-API-Key": world.keys["reviewer"], "Idempotency-Key": f"reviewer-{world.sequence}",
               "X-Correlation-ID": f"reviewer-{world.sequence}", "X-Agent-Rationale": "A person's own step"}
    sent = [(await world.history("agent.verification_approval")), (await world.history("agent.verification_verdict"))]
    if name == "closure":
        body = {"assignment_id": verdict["merge_approval"]["assignment_id"], "approval_id": verdict["merge_approval"]["id"]}
        again = await world.client.post(f"/api/agent/me/reviews/{path}", headers=headers, json=body)
        assert again.status_code == 200, again.text
    assert [len(events) for events in sent] == [1, 1 if name == "closure" else 0]
    assert [len(await world.history(title)) for title in ("agent.verification_approval", "agent.verification_verdict")] == [
        len(events) for events in sent]


# -- lost answers ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name,committed", [("requeue", False), ("requeue", True), ("routing-assessment", False), ("routing-assessment", True),
                                            ("routing-preview", False), ("routing-preview", True)])
async def test_each_write_is_read_back_after_a_lost_answer(world, name, committed):
    await world.save()
    decision = await world.decide()
    world.lose(name, committed=committed)
    row = await world.step(*decision)
    assert said(row) == ("retry_readback", "coordinator") and world.sent()[-1] == name
    # Another host has the decision, a checkout and its own profiles, and nothing of the first one.
    row = await world.step(*decision, host="second")
    assert said(row) == ("begin_attempt", "worker") and row["decision"] == "this"
    assert world.sent() == ALL[ALL.index(name) + committed:]
    await recorded(world, row)
    assert len(await world.assignments()) == 2 and len(await world.history("agent.recovery_requeued")) == 1
    versions = [event["payload"]["task_version"] for event in await world.history("agent.routing.assessment_created")]
    assert versions[-1] == (await world.task())["version"] and versions.count(versions[-1]) == 1


@pytest.mark.parametrize("moment", ["before the check", "before the request"])
async def test_two_hosts_make_one_requeue(world, moment):
    await world.save()
    decision, seen = await world.decide(), []

    async def take_over(request):
        path = request.url.path
        seen.append(path)
        second_reading = sum(name.endswith("/reviewer-feasibility") for name in seen) == 2
        if second_reading and (path.endswith("/agent/me/pm-harnesses") if moment == "before the check" else path.endswith("/requeue")):
            world.stops.clear()
            await world.by_hand("GET", "/agent/recovery")

    world.stops.append(take_over)
    row = await world.step(*decision)
    if moment == "before the check":
        assert "no longer the confirmed writer (writer_changed)" in row["blocker"] and world.sent() == []
    else:
        assert said(row) == ("resolve_refusal", "pm") and "HTTP 409 (pm_harness_writer_changed)" in row["blocker"] and world.sent() == ["requeue"]
    assert len(await world.assignments()) == 1
    assert said(await world.step(*decision, host="second")) == ("begin_attempt", "worker") and world.sent() == ALL
    assert len(await world.assignments()) == 2


# -- what became of a decision ---------------------------------------------------------------------------------------------


async def test_a_used_decision_follows_the_new_attempt(world):
    _, head = await world.save()
    decision = await world.decide()
    await world.step(*decision)
    changed = world.root / "changed.json"
    changed.write_text(json.dumps({**json.loads(decision[1].read_text()), "reason": "Finish the saved work, please"}))
    row = await world.step("--decision", changed)
    assert said(row) == ("begin_attempt", "worker") and row["decision"] == "changed" and world.sent() == []
    begun = await world.begin()
    row = await world.step(*decision)
    assert said(row) == ("continue_newer_attempt", "worker") and row["preview"] != "missing"
    world.show_commits(head)
    await world.submit(begun, head)
    assert said(await world.step(*decision)) == ("review", "reviewer")
    # The reviewer returns the work; its rework has an assignment of its own.
    await world.ask_review()
    await world.judge("reject", rework_actor_id=world.actors["worker"].id)
    assert said(await world.step(*decision)) == ("drop_decision", "pm") and world.sent() == []


async def test_an_unstarted_assignment_that_is_released_waits_again(world):
    await world.save()
    decision = await world.decide()
    row = await world.step(*decision)
    number = row["assignment_id"]
    # The task changes, so the assignment cannot begin any more.
    await world.by_hand("PATCH", f"/agent/planning/tasks/{world.task_id}", {"expected_version": (await world.task())["version"], "priority": 4})
    row = await world.step(*decision)
    assert said(row) == ("release_attempt", "pm") and row["assignment_id"] == number and world.sent() == []
    await world.by_hand("POST", f"/agent/recovery/{world.task_id}/release", {
        "expected_task_version": (await world.task())["version"], "expected_live_assignment_ids": [number], "expected_running_run_ids": [],
        "expected_claim_generation": 1, "reason": "The task changed"})
    assert said(await world.step(*decision)) == ("refresh_assessment", "pm")
    await world.assess()
    row = await world.step(*decision)
    assert said(row) == ("authorize_recovery", "pm") and "task_version" in row["blocker"] and world.sent() == []
    assert said(await world.step(*await world.decide())) == ("begin_attempt", "worker")


async def test_an_assignment_that_stays_startable_is_assessed_by_the_pm(world):
    # The iteration ends one day before its calendar year at first.
    last = utc_now().date().replace(month=12, day=31)
    if (last - utc_now().date()).days < 2:
        pytest.skip("The iteration of this test is over in the last two days of a year")
    await world.change(Iteration, world.iteration, end_date=last - timedelta(days=1))
    await world.save()
    decision = await world.decide()
    world.lose("requeue", committed=True)
    await world.step(*decision)
    version = (await world.task())["version"]
    iteration = await world.call("admin", "GET", f"/iterations/{world.iteration}")
    await world.by_hand("PATCH", f"/agent/planning/iterations/{world.iteration}", {
        "expected_revision": iteration["revision"], "end_date": last.isoformat()})
    assert (await world.task())["version"] == version + 1
    row = await world.step(*decision)
    assert said(row) == ("refresh_assessment", "pm") and world.sent() == []
    await world.assess()
    assert said(await world.step(*decision)) == ("begin_attempt", "worker") and world.sent() == ["routing-preview"]


async def test_a_requeue_by_hand_is_left_to_the_pm(world):
    await world.save()
    decision = await world.decide()
    entry = await world.tuple()
    await world.by_hand("POST", f"/agent/recovery/{world.task_id}/requeue", {**entry, "actor_id": world.actors["worker"].id, "reason": "Again"})
    row = await world.step(*decision)
    assert said(row) == ("refresh_assessment", "pm") and row["decision"] == "changed" and world.sent() == []
    await world.assess()
    row = await world.step(*decision)
    assert said(row) == ("begin_attempt", "worker") and row["preview"] == "missing" and world.sent() == []


async def test_a_recovery_assignment_made_by_hand_is_not_published(world):
    """Such an assignment has no requeue record. A requeue by hand gives it one."""
    run, saved = await world.save()
    task = await world.task()
    made = await world.by_hand("POST", "/agent/assignments", {
        "task_id": world.task_id, "actor_id": world.actors["worker"].id, "purpose": "execution", "queue_class": "recovery",
        "expected_task_version": task["version"], "reviewer_profile_id": world.actors["reviewer"].profile_id, "team_member_id": world.member})
    begun = await world.begin()
    assert begun["assignment"]["id"] == made["id"] and made["queue_class"] == "recovery"
    held, journal = await world.publish_run(begun, world.tree)
    assert "names no requeue" in str(held) and world.github.pushes == [] and world.github.pulls == []
    # The way out: the attempt is sealed and released, and the PM requeues the task.
    await world.seal(begun, [saved])
    await world.release()
    await world.estimate(begun["run"]["id"], saved)
    await world.assess()
    await world.by_hand("POST", f"/agent/recovery/{world.task_id}/requeue", {
        **await world.tuple(), "actor_id": world.actors["worker"].id, "reason": "Publish the saved work"})
    begun = await world.begin()
    held, journal = await world.publish_run(begun, world.tree)
    assert "Worker fulfillment verified" in str(held), held
    assert len(world.github.pushes) == 1 and world.github.ref("work") == saved and "resumed_from" not in journal["supervisor"]


async def test_an_assignment_that_waits_names_the_cause(world):
    await world.save()
    decision = await world.decide()
    number = (await world.step(*decision))["assignment_id"]
    later = utc_now() + timedelta(days=1)
    await world.change(AgentTaskAssignment, number, not_before=later)
    row = await world.step(*decision)
    assert said(row) == ("wait_start", "worker") and row["retry_at"][:19] == later.isoformat()[:19]
    await world.change(AgentTaskAssignment, number, not_before=None)
    before, = await world.add(Task(title="Check the example", status="active", project_id=world.project, iteration_id=world.iteration))
    await world.add(TaskDependency(task_id=world.task_id, depends_on_id=before))
    row = await world.step(*decision)
    assert said(row) == ("wait_prerequisite", "pm") and f"task {before}" in row["blocker"] and row["retry_at"] is None
    await world.change(Task, before, status="resolved")

    async def waits(request):
        if request.url.path.endswith("/agent/pipeline/page"):
            return httpx.Response(200, json={"items": [], "has_more": False, "next_cursor": None})
    world.stops.append(waits)
    worker = world.actors["worker"].id
    world.capacity[worker] = {"observation": {"state": "exhausted", "expires_at": "2099-01-05T00:00:00Z"}}
    row = await world.step(*decision)
    assert row["next_owner"]["role"] == "worker" and row["retry_at"] == "2099-01-05T00:00:00Z"
    world.capacity.clear()
    assert said(await world.step(*decision)) == ("read_work_decision", "worker")


async def test_a_preview_that_stays_refused_is_asked_for_three_times(world):
    await world.save()
    decision = await world.decide()
    world.lose("routing-preview", committed=False)
    await world.step(*decision)
    # The worker has not been in contact, so no preview names it.
    await world.change(AgentActor, world.actors["worker"].id, last_seen_at=utc_now() - timedelta(days=2))
    rows = [await world.step(*decision) for _ in range(5)]
    previews = [event for event in await world.history("agent.routing.preview_recorded") if event["payload"]["purpose"] == "execution"]
    if previews:
        assert len(previews) == 3 and "The PM reads the blockers" in rows[-1]["blocker"]
    assert rows[-1]["next_owner"]["role"] == "pm" and len(await world.assignments()) == 2


async def test_a_missing_skill_is_named_and_asked_again(world):
    for role in ("worker", "reviewer"):
        await world.grant_skill(role, 3)
    await world.confirm_runtimes()
    await world.save(**{SKILL: 3})
    decision = await world.decide()
    world.lose("routing-assessment", committed=False)
    await world.step(*decision)
    await world.grant_skill("worker", 1)
    await world.confirm_runtimes()
    row = await world.step(*decision)
    assert said(row) == ("review_routing_preview", "worker") and "(required_skill_level_insufficient)" in row["blocker"], row
    assert row["preview"] == "refused"
    await world.grant_skill("worker", 3)
    await world.confirm_runtimes()
    assert said(await world.step(*decision)) == ("begin_attempt", "worker") and world.sent() == ["routing-preview"]


@pytest.mark.parametrize("status,action,owner", [(409, "refresh_assessment", "pm"), (403, "check_access", "operator")])
async def test_a_refused_assessment_leaves_the_assignment(world, status, action, owner):
    await world.save()
    decision = await world.decide()

    async def refuse(request):
        if request.method == "POST" and request.url.path.endswith("/routing-assessment"):
            world.stops.clear()
            return httpx.Response(status, json={"detail": {"code": "routing_assessment_conflict", "message": "refused"}})
    world.stops.append(refuse)
    row = await world.step(*decision)
    assert said(row) == (action, owner) and ("routing_assessment_conflict" in row["blocker"]) is (status == 409)
    assert [found["state"] for found in await world.assignments()].count("queued") == 1
    assert said(await world.step(*decision)) == ("begin_attempt", "worker") and world.sent() == ALL[1:]
    assert len(await world.history("agent.recovery_requeued")) == 1


async def test_a_worker_that_begins_early_is_named(world):
    await world.save()
    decision = await world.decide()
    world.lose("requeue", committed=True)
    await world.step(*decision)
    await world.begin()
    row = await world.step(*decision)
    assert said(row) == ("continue_newer_attempt", "worker") and row["preview"] == "missing" and world.sent() == []


# -- holds -----------------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("change", ["brief", "prerequisite"])
async def test_a_change_of_the_work_ends_the_estimate(world, change):
    run, head = await world.save()
    decision = await world.decide()
    if change == "brief":
        task = await world.task()
        await world.by_hand("PATCH", f"/agent/planning/tasks/{world.task_id}", {
            "expected_version": task["version"], "brief": {**task["brief"], "goal": "Update the whole guide"}})
    else:
        before, = await world.add(Task(title="Check the example", status="resolved", project_id=world.project, iteration_id=world.iteration))
        await world.add(TaskDependency(task_id=world.task_id, depends_on_id=before))
    row = await world.step(*decision)
    assert said(row) == ("review_saved_work", "pm") and "basis_changed; 1.25 hours" in row["blocker"] and world.sent() == []
    await world.estimate(run, head, hours=2)
    assert said(await world.step(*decision)) == ("refresh_assessment", "pm")
    await world.assess()
    assert said(await world.step(*decision)) == ("authorize_recovery", "pm")
    assert said(await world.step(*await world.decide())) == ("begin_attempt", "worker")


@pytest.mark.parametrize("case,action", [
    ("away", "reconnect_runtime"), ("skill", "check_independent_reviewer"), ("contributor", "check_routing_independence"),
    ("other reviewer", "check_routing_independence")])
async def test_a_reviewer_who_cannot_review_holds(world, case, action):
    if case == "skill":
        await world.grant_skill("worker", 3)
        await world.confirm_runtimes()
    run, head = await world.save()
    reviewer = world.actors["reviewer"]
    if case == "away":
        await world.change(AgentActor, reviewer.id, last_seen_at=utc_now() - timedelta(days=2))
    elif case == "skill":
        await world.estimate(run, head)
        await world.assess(**{SKILL: 3})
    elif case == "contributor":
        provenance = (await world.call("admin", "GET", f"/agent/runs/{run}"))["execution_provenance"]
        await world.change(AgentRun, run, execution_provenance={**provenance, "terminal_profile_id": reviewer.profile_id})
    else:
        first, = await world.assignments()
        await world.change(AgentTaskAssignment, first["id"], reviewer_profile_id=world.actors["second"].profile_id)
        await world.estimate(run, head)
        await world.assess()
    row = await world.step()
    assert said(row) == (action, "verifier") and row["retry_at"] is None and row["blocker"], row
    assert ("keeps the reviewer profile of the first assignment" in row["blocker"]) is (case == "other reviewer")


@pytest.mark.parametrize("facts,at", [
    ({"available_units": "0", "observation": {"state": "exhausted", "expires_at": "2099-01-05T00:00:00Z"}}, "2099-01-05T00:00:00Z"),
    ({"observation": {"state": "paused", "expires_at": "2099-01-02T00:00:00Z"}}, "2099-01-02T00:00:00Z"),
    ({"observation": {"state": "reset", "expires_at": None, "next_action": "report_reading"}}, None)], ids=["week", "session", "after a session"])
async def test_a_limit_names_its_end_or_a_new_reading(world, facts, at):
    await world.save()
    world.capacity[world.actors["worker"].id] = facts
    row = await world.step()
    assert row["next_owner"]["role"] == "worker" and row["retry_at"] == at and world.sent() == []
    assert row["retry_when"] == ("When the limit ends" if at else "After a new reading of the quota")


@pytest.mark.parametrize("case,action", [("lease ended", "release_attempt"), ("sealed", "release_attempt"), ("sealed, lease ended", "release_attempt"),
                                         ("released", "requeue_by_hand"), ("ended by the worker", "requeue_by_hand")])
async def test_an_attempt_without_proven_work_names_who_acts(world, case, action):
    await world.assign()
    begun = await world.begin()
    _, head = world.branch()
    if case.startswith("sealed"):
        await world.seal(begun, [head])
    if case == "ended by the worker":
        await world.call("worker", "POST", "/agent/me/work/fail", {
            **world.fence(begun), "status": "failed", "observed_model": world.model("worker"), "output_state": "retained",
            "commit_urls": [f"{URL}/commit/{head}"], "evidence": {"cause": "out of time"}, "summary": "Not finished"})
    elif case != "sealed":
        await world.change(Task, world.task_id, claim_expires_at=utc_now() - timedelta(minutes=1))
    if case == "released":
        await world.release()
    row = await world.step()
    assert said(row) == (action, "pm") and (row["retry_at"], row["retry_when"]) == (None, "Now"), row
    assert "no saved" in row["blocker"].lower()


async def accepted_prerequisite(world, *, merged):
    """A task that an independent reviewer accepted, with a pull request that the provider merged or did not."""
    head, key, when = "a" * 40, f"{REPO}#101", utc_now()
    number, = await world.add(Task(title="Write the example", status="closed", project_id=world.project, iteration_id=world.iteration,
                                   resolved_at=when, accepted_at=when, accepted_version=1))
    reviewer, = await world.add(Principal(kind="human", display_name="Reviewer"))
    worker = world.actors["second"].id
    assignment, = await world.add(AgentTaskAssignment(task_id=number, actor_id=worker, purpose="execution", state="fulfilled", task_version=1))
    run, = await world.add(AgentRun(task_id=number, actor_id=worker, assignment_id=assignment, claim_generation=1, status="succeeded",
                                    ended_at=when, commit_url=f"{URL}/commit/{head}", pr_url=f"{URL}/pull/101"))
    response = {"task": {"id": number, "status": "resolved", "version": 1, "brief_revision": 1, "artifact_revision": 1, "resolved_at": when.isoformat()},
                "assignment": {"id": assignment, "task_version": 1},
                "run": {"id": run, "actor_id": worker, "status": "succeeded", "commit_url": f"{URL}/commit/{head}", "pr_url": f"{URL}/pull/101",
                        "artifact_links": []}}
    task = await world.call("admin", "GET", f"/tasks/{number}")
    response["task"].update({name: task[name] for name in ("version", "brief_revision", "artifact_revision")})
    await world.change(Task, number, accepted_version=task["version"], accepted_by_principal_id=reviewer)
    await world.add(
        AgentIdempotencyRecord(actor_id=worker, operation="work.submit", target_type="assignment", target_id=assignment, idempotency_key="done",
                               request_hash="a" * 64, response_payload=json.dumps({"response": response})),
        TaskReviewRecord(task_id=number, original_task_id=number, task_version=task["version"], brief_revision=task["brief_revision"],
                         artifact_revision=task["artifact_revision"], principal_id=reviewer, verdict="accept", kind="review", reason="Accepted",
                         evidence="{}"),
        ExternalLink(entity_type="task", entity_id=number, provider="github", external_key=key, url=f"{URL}/pull/101",
                     status="merged" if merged else "open", metadata_json={
                         "github_type": "pull_request", "owner": REPO.split("/")[0], "repo": REPO.split("/")[1], "repo_full_name": REPO,
                         "number": 101, "head_sha": head, "base_ref": "main", "merged": merged,
                         **({"merge_commit_sha": "e" * 40} if merged else {})},
                     github_merge_observation={"external_key": key, "base_ref": "main", "merge_commit_sha": "e" * 40} if merged else None))
    return number


@pytest.mark.parametrize("case,held", [("active", True), ("resolved", False), ("closed", False), ("not merged", True), ("merged", False)])
async def test_prerequisites_hold_until_they_are_done(world, case, held):
    if case in ("not merged", "merged"):
        await world.change(Iteration, world.iteration, require_merged_prerequisites=True, prerequisite_repository=REPO, prerequisite_branch="main")
        before = await accepted_prerequisite(world, merged=case == "merged")
        await world.add(TaskDependency(task_id=world.task_id, depends_on_id=before))
        run, head = await world.save() if case == "merged" else await saved_before(world)
    else:
        before, = await world.add(Task(title="Write the example", status="resolved", project_id=world.project, iteration_id=world.iteration))
        await world.add(TaskDependency(task_id=world.task_id, depends_on_id=before))
        await world.save()
        await world.change(Task, before, status=case)
    row = await world.step()
    if held:
        assert said(row)[0] == "wait_prerequisite" and f"task {before}" in row["blocker"] and row["retry_at"] is None and world.sent() == []
        assert row["next_owner"]["role"] == "pm" and ("provider_merge_not_confirmed" in row["blocker"]) is (case == "not merged")
    else:
        assert said(await world.step(*await world.decide())) == ("begin_attempt", "worker"), row


async def saved_before(world):
    """The attempt began before the iteration required merged prerequisites."""
    await world.change(Iteration, world.iteration, require_merged_prerequisites=False)
    found = await world.save()
    await world.change(Iteration, world.iteration, require_merged_prerequisites=True)
    return found


@pytest.mark.parametrize("case,action,owner", [
    ("approval", "await_owner_approval", "owner"), ("assessment", "refresh_assessment", "pm"), ("risk", "review_plan", "pm"),
    ("worker busy", "finish_current_work", "worker"), ("another worker busy", None, None)])
async def test_the_other_checks_of_a_new_assignment(world, case, action, owner):
    await world.save()
    decision = await world.decide()
    if case == "approval":
        async def waiting(request):
            if request.url.path.endswith(f"/tasks/{world.task_id}/approvals"):
                return httpx.Response(200, json={"task_id": world.task_id, "waiting_on": ["owner"]})
        world.stops.append(waiting)
    elif case == "assessment":
        await world.by_hand("PATCH", f"/agent/planning/tasks/{world.task_id}", {
            "expected_version": (await world.task())["version"], "priority": 4})
    elif case == "risk":
        world.plan["risk_count"] = 1
    else:
        role = "worker" if case == "worker busy" else "second"
        other, = await world.add(Task(title="Another guide", status="planned", project_id=world.project, iteration_id=world.iteration))
        await world.add(AgentTaskAssignment(task_id=other, actor_id=world.actors[role].id, purpose="execution", state="queued", task_version=1))
    row = await world.step(*decision)
    assert said(row) == ((action, owner) if action else ("begin_attempt", "worker")), row
    assert (world.sent() == ALL) is (action is None)


@pytest.mark.parametrize("state", ["blocked", "postponed", "canceled"])
async def test_work_that_was_stopped(world, state):
    await world.save()
    decision = await world.decide()
    changes = {"blocked": {"blocked_reason": "Waiting for a decision"}, "postponed": {"status": "postponed"}, "canceled": {"canceled_at": utc_now()}}
    await world.change(Task, world.task_id, **changes[state])
    row = await world.step(*decision)
    assert said(row) == (("resolve_task_blockers" if state == "blocked" else "drop_decision"), "pm"), row
    assert world.sent() == [] and (state == "blocked" or "waits no longer" in row["blocker"])
    if state != "blocked":
        world.quiet = True
        assert (await world.deliver())[2] is None


# -- other people, other runtimes, old claims ---------------------------------------------------------------------------------------


async def test_a_new_process_needs_no_conversation(world):
    run, saved = await world.save(session="private-session-7")
    row = await world.step(*await world.decide(runtime="cloud"))
    assert said(row) == ("begin_attempt", "worker") and "private-session-7" not in json.dumps(row)
    assert "runtime cloud." in await world.reason(row["assignment_id"])
    # Another process of the worker knows its key and has a repository with the commit.
    begun = await world.begin(kind="cloud")
    context = await world.call("worker", "GET", f"/agent/tasks/{world.task_id}/context?assignment_id={begun['assignment']['id']}")
    event, = [item["payload"] for item in context["timeline"] if item["title"] == "agent.recovery_requeued"]
    assert (event["retained_work"]["run_id"], event["retained_work"]["evidence_revision"]) == (run, saved)
    tree = world.root / "another place"
    git(world.checkout, "worktree", "add", "-q", "-b", "again", str(tree), event["retained_work"]["evidence_revision"])
    world.show_commits(saved)
    held, journal = await world.publish_run(begun, tree)
    assert "Worker fulfillment verified" in str(held), held
    assert journal["supervisor"]["resumed_from"]["commit"] == journal["head"] == saved
    first, second = [await world.call("admin", "GET", f"/agent/runs/{number}") for number in (run, begun["run"]["id"])]
    assert (first["tool_name"], second["tool_name"]) == (KIND, "cloud")


async def test_another_worker_needs_a_new_plan_and_a_new_decision(world):
    run, head = await world.save()
    decision = await world.decide()
    second = world.actors["second"]
    await world.replace_worker()
    row = await world.step(*decision)
    assert said(row) == ("review_saved_work", "pm") and world.sent() == []
    await world.estimate(run, head)
    await world.assess()
    row = await world.step(*await world.decide())
    assert said(row) == ("begin_attempt", "worker") and row["next_owner"]["actor_id"] == second.id, row
    begun = await world.begin("second")
    world.show_commits(head)
    await world.submit(begun, head, role="second")
    async with world.factory() as db:
        task = await db.get(Task, world.task_id)
        found = (await db.scalars(select(AgentTaskAssignment).where(AgentTaskAssignment.task_id == task.id))).all()
        history = await prospective_review_history(db, task, found)
    assert {row["actor_id"] for row in history.contributors} == {world.actors["worker"].id, second.id}
    assert (await world.call("admin", "GET", f"/agent/runs/{run}"))["actor_id"] == world.actors["worker"].id


async def test_the_first_author_does_not_review_the_work_of_the_second(world):
    run, head = await world.save()
    await world.replace_worker(reviewer="worker")
    await world.estimate(run, head)
    await world.assess()
    row = await world.step()
    assert row["next_owner"]["role"] == "verifier" and row["retry_when"] == "When the check passes" and "proposal" not in row, row


async def test_lost_permissions_stop_the_next_write(world):
    _, head = await world.save()
    decision, pm = await world.decide(), world.actors["pm"]
    scopes = json.loads(pm.scopes)

    async def withdraw(request):
        if request.url.path.endswith("/requeue"):
            world.stops.clear()
            await world.change(AgentActor, pm.id, scopes=json.dumps([name for name in scopes if name != "recovery:write"]))

    world.stops.append(withdraw)
    row = await world.step(*decision)
    assert said(row) == ("check_access", "operator") and len(await world.assignments()) == 1
    await world.change(AgentActor, pm.id, scopes=json.dumps(scopes))
    assert said(await world.step(*decision)) == ("begin_attempt", "worker")
    # The worker loses the project before it begins, and later before it submits.
    team, = await world.add(OperatingTeam(name="Project team"))
    await world.add(*(OperatingTeamMember(team_id=team, agent_id=world.actors[role].id) for role in ("pm", "reviewer")))
    await world.change(Project, world.project, team_override_id=team)
    work = await world.call("worker", "GET", "/agent/me/work")
    assert work["state"] != "start_assigned" and len(await world.history("agent.work_began")) == 1
    async with world.factory() as db:
        await db.execute(delete(OperatingTeamMember))
        await db.execute(update(Project).values(team_override_id=None))
        await db.execute(delete(OperatingTeam))
        await db.commit()
    begun = await world.begin()
    await world.change(AgentActor, world.actors["worker"].id, enabled=False)
    with pytest.raises(AssertionError, match="submit"):
        await world.submit(begun, head)
    assert await world.history("agent.work_submitted") == []
