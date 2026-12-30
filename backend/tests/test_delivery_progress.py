"""What task reads say of checks, the merge and deployments after real GitHub catch-ups."""

from datetime import datetime, timedelta
import json

import httpx
import pytest
from sqlalchemy import select

from app.models.agent import TaskEvent
from app.models.external_link import ExternalLink
from app.models.github import GitHubStatusAutomationRule
from app.models.project import Project
from app.models.release import release_tasks
from app.models.task import Task
from app.config import get_settings
from app.schemas.github import GitHubStatusAutomationRuleCreate
from app.schemas.task import TaskUpdate
from app.services import delivery_evidence as evidence_module
from app.services.delivery_evidence import delivery_evidence
from app.services.delivery_merge_gate import merge_hold
from app.services.delivery_time_github import MAX_FURTHER_READS
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_automation_service import GitHubStatusAutomationService
from app.services.github_status_service import GitHubReadsDisabled
from app.services.task_service import TaskService
from app.utils.time import as_utc, utc_now
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.delivery_time_world import (
    ACCEPTANCE, MERGE, R1, FakeActions, World, broken, job, rate_limited,
)

pytestmark = both_databases
# Revisions of the repository that do not contain the merge, and ones that do.
OLDER, HOTFIX, LATER, LATEST = "3" * 40, "5" * 40, "4" * 40, "6" * 40
# A revision of another repository: this one does not know it.
FOREIGN = "7" * 40
RUNS = "/actions/runs"
# What a catch-up of one pull request asks before its further reads.
TODAY = ["/pulls/39", f"/commits/{R1}/check-runs"]


@pytest.fixture
def world(db_session):
    return World(db_session)


@pytest.fixture
def github(monkeypatch):
    fake = FakeActions().install(monkeypatch)
    fake.compare.update({OLDER: "behind", HOTFIX: "diverged", LATER: "ahead", LATEST: "ahead", R1: "behind"})
    fake.failing[f"/compare/{MERGE}...{FOREIGN}"] = httpx.Response(404, json={})
    return fake


def checks_answer(*items, total=None):
    rows = [{"status": status, "conclusion": conclusion} for status, conclusion in items]
    return httpx.Response(200, json={"total_count": len(rows) if total is None else total, "check_runs": rows})


def on_merge(github, number, *jobs, conclusion="success", status="completed", workflow=None):
    """A workflow run of the push that the merge made on the target branch."""
    github.run(number, *jobs, revision=MERGE, branch="main", event="push", conclusion=conclusion, status=status,
               workflow=workflow or (number, f".github/workflows/{number}.yml"))


async def evidence(world, task):
    await world.db.commit()
    await world.db.refresh(task)
    found = (await delivery_evidence(world.db, [task], keep_accepted_merge=True)).get(task.id)
    if found is None:
        return None
    read = found.model_dump(mode="json")
    # Details without a record are left out of an answer; here each reads as None, so that a test can name it.
    read.setdefault("post_merge_checks", None)
    read.setdefault("other_pull_requests", None)
    for part, names in ((read["checks"], ("counts", "unfinished_long_ago", "total", "observed_at")),
                        (read["post_merge_checks"] or {}, ("counts", "unfinished_long_ago", "observed_at")),
                        (read["deployment"], ("environment", "source_revision", "own_not_compared", "acceptance_decision"))):
        for name in names:
            part.setdefault(name, None)
    read["deployment"].setdefault("environments", [])
    for item in read["deployment"]["environments"]:
        item.setdefault("reason", None)
        item.setdefault("later_not_compared", None)
    return read


async def merged(world, github, *, accepted="11:05", **release):
    """Merged work, read once, in a release."""
    task = await world.delivered(start="09:40", end="09:50")
    github.pull(merged="10:20")
    github.commits[39] = [github.commit(R1, "09:30")]
    await world.catch_up(task)
    if accepted:
        await world.accept(task, accepted)
    return task, await world.release(task, **release)


def shown(found):
    return [(item["environment"], item["status"], item["reason"]) for item in found["deployment"]["environments"]]


async def production(world, task):
    states = shown(await evidence(world, task))
    assert len(states) <= 1, states
    return None if not states else states[0][1:]


# The checks after the merge


async def test_the_checks_after_the_merge_are_read_with_their_counts(world, github):
    on_merge(github, 1, job(1, "10:21", "10:30"))
    on_merge(github, 2, status="in_progress", conclusion=None)
    task, _ = await merged(world, github)
    found = (await evidence(world, task))["post_merge_checks"]
    assert (found["state"], found["counts"]) == ("pending", {"success": 1, "running": 1})
    on_merge(github, 2, job(2, "10:21", "10:40"))
    await world.catch_up(task)
    found = (await evidence(world, task))["post_merge_checks"]
    assert (found["state"], found["counts"]) == ("success", {"success": 2})
    assert found["observed_at"]


@pytest.mark.parametrize(("others", "counts"), [
    # A run that was cancelled before any runner took its job.
    ([("cancelled", [job(20, "10:21", "10:40", conclusion="cancelled", runner=0, steps=0)])], {"success": 1, "cancelled": 1}),
    ([("startup_failure", [])], {"success": 1, "startup_failure": 1}),
    ([("failure", [job(20, "10:21", "10:40", conclusion="failure")]), ("cancelled", []), ("cancelled", [])],
     {"success": 1, "failure": 1, "cancelled": 2}),
], ids=["never-ran", "startup-failure", "one-failed-two-cancelled"])
async def test_a_run_without_a_job_is_not_hidden_by_one_that_passed(world, github, others, counts):
    on_merge(github, 1, job(1, "10:21", "10:30"))
    for number, (conclusion, jobs) in enumerate(others, 2):
        on_merge(github, number, *jobs, conclusion=conclusion)
    task, _ = await merged(world, github)
    found = (await evidence(world, task))["post_merge_checks"]
    assert (found["state"], found["counts"]) == ("failure", counts)


@pytest.mark.parametrize("conclusion", ["cancelled", "stale"])
async def test_a_newer_run_of_the_same_workflow_takes_a_cancelled_one_over(world, github, conclusion):
    on_merge(github, 1, conclusion=conclusion, workflow=(1, "ci.yml"))
    on_merge(github, 2, job(2, "10:21", "10:30"), workflow=(1, "ci.yml"))
    task, _ = await merged(world, github)
    found = (await evidence(world, task))["post_merge_checks"]
    assert (found["state"], found["counts"]) == ("success", {"success": 1, "replaced": 1})


async def test_a_skipped_run_takes_nothing_over_after_the_merge(world, github):
    on_merge(github, 1, conclusion="cancelled", workflow=(1, "ci.yml"))
    on_merge(github, 2, conclusion="skipped", workflow=(1, "ci.yml"))
    on_merge(github, 3, job(3, "10:21", "10:30"))
    task, _ = await merged(world, github)
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "failure"


@pytest.mark.parametrize("failure", [broken(), rate_limited(), "row"], ids=["server-error", "rate-limit", "unusable-row"])
@pytest.mark.parametrize("seen", [False, True], ids=["after-a-success", "with-a-seen-failure"])
async def test_a_list_that_cannot_be_read_proves_no_success(world, github, failure, seen):
    on_merge(github, 1, job(1, "10:21", "10:30"))
    if seen:
        on_merge(github, 2, conclusion="failure")
    task, _ = await merged(world, github)
    assert (await evidence(world, task))["post_merge_checks"]["state"] == ("failure" if seen else "success")
    if failure == "row":
        on_merge(github, 3, job(3, "10:21", "10:30"))
        github.shown[3] = {**next(run for run in github.runs if run["id"] == 3), "status": 7}
        expected = "failure" if seen else "unknown"
    else:
        github.failing[f"{RUNS}?branch="] = failure
        expected = "unknown"
    await world.catch_up(task)
    assert (await evidence(world, task))["post_merge_checks"]["state"] == expected


async def test_nothing_read_is_told_apart_from_read_without_a_result(world, github):
    github.token = ""  # No token: the further reads are not made.
    task, _ = await merged(world, github)
    found = await evidence(world, task)
    assert (found["merge"]["state"], found["post_merge_checks"]["state"]) == ("merged", "not_read")
    github.token = "fixture-token"
    github.failing[f"{RUNS}?branch="] = broken()
    await world.catch_up(task)
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "unknown"


async def test_a_failed_read_of_the_pull_request_keeps_the_merge_and_no_verdict(world, github):
    on_merge(github, 1, job(1, "10:21", "10:30"))
    task, _ = await merged(world, github)
    github.failing["/pulls/39"] = broken()
    await world.catch_up(task)
    found = await evidence(world, task)
    assert (found["merge"]["state"], found["post_merge_checks"]["state"], found["checks"]["state"]) == (
        "merged", "unknown", "unknown")


async def record(world, task, payload, actor_type="github"):
    world.db.add(TaskEvent(task_id=task.id, actor_type=actor_type, event_type="delivery.stages_recorded",
                           payload=json.dumps({"origin": "github", **payload})))
    await world.db.commit()


def verdict(merge, state, read_at):
    return {"post_merge": [{"pull_request": "example/project#39", "merge_commit": merge, "state": state,
                            "counts": {state: 1}, "read_at": read_at}]}


async def test_only_githubs_newest_verdict_for_this_merge_counts(world, github):
    github.token = ""
    task, _ = await merged(world, github)
    # An agent or a person cannot state what GitHub listed.
    await record(world, task, verdict(MERGE, "success", "2026-12-16T00:00:00Z"), actor_type="agent")
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "not_read"
    await record(world, task, verdict(MERGE, "failure", "2026-12-16T02:00:00Z"))
    await record(world, task, verdict(MERGE, "success", "2026-12-16T01:00:00Z"))  # Read earlier, stored later.
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "failure"
    await record(world, task, verdict("9" * 40, "success", "2026-12-16T03:00:00Z"))  # Another merge commit.
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "not_read"


@pytest.mark.parametrize("kind", ["checks", "post_merge_checks"])
async def test_checks_are_called_running_only_while_the_read_is_recent(world, github, monkeypatch, kind):
    if kind == "checks":
        task = await world.delivered()
        github.pull()
        github.failing[f"/commits/{R1}/check-runs"] = checks_answer(("in_progress", None))
    else:
        on_merge(github, 1, status="in_progress", conclusion=None)
        task = await world.delivered()
        github.pull(merged="10:20")
    await world.catch_up(task)
    observed = (await evidence(world, task))[kind]
    read_at = as_utc(datetime.fromisoformat(observed["observed_at"].replace("Z", "+00:00")))
    assert (observed["state"], observed["unfinished_long_ago"]) == ("pending", None)
    for minutes, long_ago in ((119, None), (121, True)):
        monkeypatch.setattr(evidence_module, "utc_now", lambda: read_at + timedelta(minutes=minutes))
        assert (await evidence(world, task))[kind]["unfinished_long_ago"] is long_ago
    # A new read says the same and is recent again, so its time has to be stored again.
    monkeypatch.setattr(evidence_module, "utc_now", utc_now)
    await world.catch_up(task)
    again = (await evidence(world, task))[kind]
    assert again["observed_at"] > observed["observed_at"] and again["unfinished_long_ago"] is None


async def test_counts_stay_in_the_events_and_out_of_the_link_metadata(world, github):
    task, _ = await merged(world, github)
    link = await world.db.scalar(select(ExternalLink).where(ExternalLink.entity_id == task.id))
    await world.db.refresh(link)
    assert "checks_counts" not in link.metadata_json and link.metadata_json["checks_state"] == "success"
    assert (await evidence(world, task))["checks"]["counts"] == {"success": 1}


async def test_a_stored_success_of_a_full_page_without_counts_is_unknown(world, github):
    task = await world.delivered()
    github.pull()
    github.failing[f"/commits/{R1}/check-runs"] = checks_answer(*[("completed", "success")] * 100)
    await world.catch_up(task)
    assert (await evidence(world, task))["checks"]["state"] == "success"
    # As an earlier release stored it: no counts in the refresh event.
    events = (await world.db.scalars(select(TaskEvent).where(
        TaskEvent.task_id == task.id, TaskEvent.event_type == "task_context_changed"))).all()
    for event in events:
        payload = json.loads(event.payload)
        for entry in (payload.get("details") or {}).get("applied") or []:
            entry.pop("checks_counts", None)
        event.payload = json.dumps(payload)
    await world.db.commit()
    found = await evidence(world, task)
    assert (found["checks"]["state"], found["checks"]["total"]) == ("unknown", 100)
    view = await GitHubReconciliationService(world.db).view(task.id)
    assert view["pull_requests"][0]["checks"]["state"] == "unknown"


async def test_a_failed_check_beside_a_running_one_is_the_workers(world, github):
    task = await world.delivered()
    github.pull()
    github.failing[f"/commits/{R1}/check-runs"] = checks_answer(("completed", "failure"), ("in_progress", None))
    view = await world.catch_up(task)
    pull = view["pull_requests"][0]
    assert (pull["checks"]["state"], pull["next_owner"], pull["next_action_code"]) == ("failure", "worker", "checks_failing")
    found = await evidence(world, task)
    assert (found["checks"]["state"], found["checks"]["counts"], found["next_owner"]) == (
        "failure", {"failure": 1, "running": 1}, "worker")


# Deployments


async def steps(world, github, task, release, *items):
    """"clock revision decision [environment]" deploys; "read" catches up."""
    revisions = {"merge": MERGE, "older": OLDER, "hotfix": HOTFIX, "later": LATER, "latest": LATEST, "foreign": FOREIGN,
                 "branch": R1}
    for item in items:
        if item == "read":
            await world.catch_up(task)
            continue
        clock, revision, decision, *where = item.split()
        await world.deploy(release, revisions[revision], clock, decision, **({"environment": where[0]} if where else {}))


@pytest.mark.parametrize(("case", "expected"), [
    (["11:30 later blocked", "read"], ("failed", None)),
    (["11:30 later accepted", "read", "12:30 latest blocked", "read"], ("failed", None)),
    (["11:30 later accepted", "read", "12:30 later blocked", "read"], ("failed", None)),
    (["10:00 older accepted", "11:30 later accepted", "12:30 older accepted", "13:30 latest accepted", "read"], ("deployed", None)),
    (["11:30 later accepted", "read", "12:30 hotfix accepted", "read"], ("replaced", None)),
    (["10:00 older accepted", "11:30 merge accepted", "12:30 older blocked", "read"], ("not_verified", None)),
    (["10:00 older accepted", "11:30 merge accepted", "12:30 older not_run", "read"], ("not_verified", None)),
    (["10:00 older accepted", "11:30 merge accepted", "12:30 older accepted", "read", "13:00 hotfix blocked", "read",
      "13:30 older not_run", "read"], ("rolled_back", None)),
    (["10:00 older accepted", "11:30 merge accepted", "12:30 older accepted"], ("unknown", "earlier_revision")),
    (["11:30 merge accepted", "12:00 later blocked", "13:00 latest accepted"], ("deployed", None)),
    (["11:30 merge accepted", "12:00 later accepted", "read", "13:00 hotfix blocked", "read"], ("not_verified", None)),
    (["11:30 merge accepted", "12:00 latest accepted", "13:00 hotfix blocked", "read"],
     ("unknown", "attempt_after_not_compared")),
    (["11:30 merge not_run"], ("not_verified", None)),
    (["10:00 older accepted", "11:30 merge blocked", "12:00 older blocked", "read"], ("failed", None)),
    (["10:00 older accepted", "11:30 merge blocked", "12:00 older not_run", "read"], ("failed", None)),
    (["11:30 merge accepted", "12:00 merge blocked"], ("failed", None)),
    (["11:30 merge accepted", "12:00 merge blocked", "12:30 merge accepted"], ("deployed", None)),
    (["10:00 branch accepted", "read", "11:30 branch accepted", "read"], None),
    (["11:30 branch accepted", "read"], None),
    (["11:30 older accepted", "read"], None),
], ids=["blocked-never-accepted", "newer-blocked", "same-revision-blocked", "forward-again", "hotfix", "older-blocked",
        "older-not-run", "rolled-back-then-failed-attempts", "older-again-not-compared", "blocked-then-accepted-unread",
        "compared-then-hotfix-blocked", "attempt-after-unread", "not-run", "failed-then-going-back-blocked",
        "failed-then-going-back-not-run", "accepted-then-blocked", "blocked-then-accepted",
        "branch-head-before-and-after-the-merge", "branch-head", "never-held"])
async def test_the_newest_deployment_of_an_environment_decides(world, github, case, expected):
    task, release = await merged(world, github)
    await steps(world, github, task, release, *case)
    assert await production(world, task) == expected


async def test_a_rollback_is_unknown_until_it_is_compared(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 older accepted", "11:30 merge accepted", "read")
    found = await evidence(world, task)
    assert (found["deployment"]["state"], found["deployment"]["environment"], found["deployment"]["source_revision"]) == (
        "deployed", "production", MERGE)
    await steps(world, github, task, release, "12:30 older accepted")
    found = await evidence(world, task)
    assert (found["deployment"]["state"], shown(found)) == ("unknown", [("production", "unknown", "earlier_revision")])
    await steps(world, github, task, release, "read")
    assert await production(world, task) == ("rolled_back", None)
    await steps(world, github, task, release, "13:30 merge accepted")
    assert await production(world, task) == ("deployed", None)


async def test_one_deployment_reads_with_the_time_that_ends_the_elapsed_span(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 merge accepted staging")
    found = await evidence(world, task)
    assert (found["deployment"]["state"], found["deployment"]["environment"]) == ("deployed", "staging")
    assert found["deployment"]["deployed_at"] == (await world.read(task))["acceptance_to_deployment"]["finished_at"]
    assert found["last_activity_at"] == found["deployment"]["deployed_at"]


async def test_a_rolled_back_environment_stands_before_a_deployed_one(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 older accepted", "11:30 merge accepted", "12:00 older accepted", "read",
                "12:30 merge accepted staging")
    assert [item[:2] for item in shown(await evidence(world, task))] == [("production", "rolled_back"), ("staging", "deployed")]


@pytest.mark.parametrize(("answer", "expected"), [("ahead", "deployed"), ("behind", "replaced")])
async def test_a_revision_pushed_after_its_deployment_is_still_compared(world, github, answer, expected):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 merge accepted", "12:00 foreign accepted", "read")
    assert await production(world, task) == ("deployed", None)
    del github.failing[f"/compare/{MERGE}...{FOREIGN}"]
    github.compare[FOREIGN] = answer
    await world.catch_up(task)
    assert await production(world, task) == (expected, None)


async def test_a_failed_check_after_the_merge_is_not_hidden_by_a_running_one(world, github):
    on_merge(github, 1, job(1, "10:21", "10:30", conclusion="failure"), conclusion="failure")
    on_merge(github, 2, status="in_progress", conclusion=None)
    task, _ = await merged(world, github)
    found = (await evidence(world, task))["post_merge_checks"]
    assert (found["state"], found["counts"], found["unfinished_long_ago"]) == ("failure", {"failure": 1, "running": 1}, None)


async def test_a_disabled_agent_undoes_no_merge_and_no_deployment(world, github):
    from app.models.agent import AgentActor
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 merge accepted")
    before = await evidence(world, task)
    for actor in await world.db.scalars(select(AgentActor)):
        actor.is_active = False
    await world.db.commit()
    assert await evidence(world, task) == before


async def test_a_move_to_another_project_ends_the_acceptance_and_with_it_the_kept_target(world, github):
    task, _ = await merged(world, github)
    task.iteration_id = None  # Only backlog work can change its project.
    other = Project(name="Elsewhere")
    world.db.add(other)
    await world.db.commit()
    await merge_rule(world, "main")
    assert (await evidence(world, task))["merge"]["state"] == "merged"
    await GitHubStatusAutomationService(world.db).create_rule(GitHubStatusAutomationRuleCreate(
        name="Implement on merge elsewhere", github_event_type="github_pr_merged", enabled=True, from_status="active",
        target_status="resolved", target_branch="stable", project_id=other.id))
    await world.db.commit()
    await TaskService(world.db).update(task.id, TaskUpdate(project_id=other.id, expected_version=task.version))
    await world.db.commit()
    found = await evidence(world, task)
    assert (found["review"]["state"], found["merge"]["state"]) == ("unknown", "wrong_target")


async def test_a_later_revision_is_deployed_until_a_comparison_says_otherwise(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 merge accepted", "12:00 hotfix accepted")
    environment = (await evidence(world, task))["deployment"]["environments"][0]
    assert (environment["status"], environment["later_not_compared"]) == ("deployed", True)
    await steps(world, github, task, release, "read")
    assert await production(world, task) == ("replaced", None)


async def test_an_accepted_deployment_of_a_later_revision_counts_once_compared(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 later accepted")
    found = await evidence(world, task)
    assert (found["deployment"]["environments"], found["deployment"]["own_not_compared"]) == ([], True)
    await steps(world, github, task, release, "read")
    found = await evidence(world, task)
    assert (found["deployment"]["state"], found["deployment"]["source_revision"], found["deployment"]["own_not_compared"]) == (
        "deployed", LATER, None)


async def test_a_release_without_the_task_deploys_in_its_environment(world, github):
    task, release = await merged(world, github)
    other = await world.release()
    await world.deploy(other, LATER, "11:00")
    await world.deploy(release, MERGE, "11:30")
    await world.deploy(other, LATER, "12:00")
    await world.catch_up(task)
    assert await production(world, task) == ("deployed", None)


async def test_another_repositorys_revision_never_takes_the_work_away(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 foreign accepted", "11:30 merge accepted", "12:00 foreign accepted")
    assert await production(world, task) == ("unknown", "earlier_revision")
    await steps(world, github, task, release, "read")
    assert await production(world, task) == ("deployed", None)
    await steps(world, github, task, release, "13:00 foreign blocked")
    assert await production(world, task) == ("deployed", None)


async def test_a_revision_github_does_not_know_is_passed_over_and_asked_again(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 older accepted", "11:30 merge accepted", "12:00 older accepted",
                "12:30 foreign accepted")
    github.sent()
    await steps(world, github, task, release, "read")
    assert [path[-40:] for path in github.sent("/compare/")].count(FOREIGN) == 1
    assert await production(world, task) == ("unknown", "earlier_revision")
    await steps(world, github, task, release, "read")
    assert await production(world, task) == ("rolled_back", None)
    # Nothing else waits, so it is asked again; a revision that was pushed meanwhile answers then.
    del github.failing[f"/compare/{MERGE}...{FOREIGN}"]
    github.compare[FOREIGN] = "ahead"
    github.sent()
    await steps(world, github, task, release, "read")
    assert any(path.endswith(FOREIGN) for path in github.sent("/compare/"))
    assert await production(world, task) == ("deployed", None)


async def test_environments_are_read_apart_and_named_worst_first(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "11:30 merge blocked production", "11:40 merge accepted staging", "read")
    found = await evidence(world, task)
    assert shown(found) == [("production", "failed", None), ("staging", "deployed", None)]
    assert found["deployment"]["state"] == "unknown" and found["deployment"]["environment"] is None


@pytest.mark.parametrize("case", ["behind", "other-environment", "other-project"])
async def test_what_is_no_deployment_of_the_merge(world, github, case):
    task, release = await merged(world, github, environment="production" if case == "other-environment" else None)
    if case == "behind":
        await world.deploy(release, OLDER, "11:30")
    elif case == "other-environment":
        await world.deploy(release, MERGE, "11:30", environment="staging")
    else:
        elsewhere = Project(name="Elsewhere")
        world.db.add(elsewhere)
        await world.db.flush()
        await world.db.execute(release_tasks.delete())
        release.project_id = elsewhere.id
        await world.db.commit()
        await world.db.refresh(task)
        await world.db.execute(release_tasks.insert().values(release_id=release.id, task_id=task.id))
        await world.db.commit()
        await world.deploy(release, MERGE, "11:30")
    await world.catch_up(task)
    assert await production(world, task) is None


async def test_the_comparisons_stay_within_the_catch_up(world, github):
    task, release = await merged(world, github)
    for index in range(12):
        await world.deploy(await world.release(), f"{index + 10:040x}", f"11:{index:02d}", environment=f"preview-{index}")
    await world.deploy(release, f"{1:040x}", "12:00", "blocked")
    await world.deploy(release, f"{2:040x}", "12:30", "blocked", environment="staging")
    github.compare.update({f"{1:040x}": "ahead", f"{2:040x}": "ahead"})
    github.sent()
    await world.catch_up(task)
    asked = github.sent("/compare/")
    assert len(asked) == 2  # One per environment the task's release deployed to; none for the others.


async def test_reads_compare_nothing_and_switched_off_reads_send_nothing(world, github, monkeypatch):
    from app.services import github_status_service
    task, release = await merged(world, github)
    await world.deploy(release, LATER, "11:30", "blocked")
    github.sent()
    await evidence(world, task)
    assert github.sent() == []
    monkeypatch.setattr(github_status_service, "github_reads_state", lambda *_: "off")
    with pytest.raises(GitHubReadsDisabled):
        await world.catch_up(task)
    assert github.sent() == []


async def test_each_task_of_a_page_reads_the_deployments_of_its_own_project(world, github):
    """Two projects' tasks read together: neither sees what the other's releases deployed."""
    task, release = await merged(world, github)
    world.project = world.iteration = None
    other = await world.delivered(pull=41)
    github.pull(41, merged="10:20", branch="other")
    await world.catch_up(other)
    other_release = await world.release(other)
    assert other.project_id != task.project_id
    await world.deploy(release, OLDER, "10:00")
    await world.deploy(release, MERGE, "11:30")
    await world.deploy(other_release, OLDER, "12:30")
    await world.deploy(other_release, MERGE, "11:00", environment="elsewhere")
    await world.db.commit()
    await world.db.refresh(task)
    await world.db.refresh(other)
    found = await delivery_evidence(world.db, [task, other])
    listed = {key: [(item.environment, item.status) for item in value.deployment.environments] for key, value in found.items()}
    assert listed == {task.id: [("production", "deployed")], other.id: [("elsewhere", "deployed")]}


async def test_the_elapsed_times_still_end_at_the_first_accepted_deployment(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 older accepted", "11:30 merge accepted", "read")
    before = (await world.read(task))["acceptance_to_deployment"]
    await steps(world, github, task, release, "12:30 older accepted", "read", "15:30 merge accepted", "read")
    assert (await world.read(task))["acceptance_to_deployment"] == before
    assert (before["seconds"], before["code"]) == (1500, None)


async def test_work_without_a_pull_request_is_deployed_by_its_submitted_commit(world, github):
    task = await world.task()
    await world.run(task, "09:40", "09:50", revision=R1)
    await world.status(task, "09:50", "resolved")
    release = await world.release(task)
    await world.deploy(release, OLDER, "10:00")
    await world.deploy(release, R1, "11:30")
    found = await evidence(world, task)
    assert (found["merge"]["state"], found["post_merge_checks"], shown(found)) == (
        "unknown", None, [("production", "deployed", None)])
    await world.deploy(release, LATEST, "11:45")
    assert await production(world, task) == ("deployed", None)
    await world.deploy(release, OLDER, "12:00")
    assert await production(world, task) == ("unknown", "earlier_revision")
    await world.deploy(release, LATER, "12:30", "blocked")
    assert await production(world, task) == ("unknown", "attempt_not_compared")
    github.sent()
    assert github.sent("/compare/") == []


async def merge_rule(world, branch):
    rules = (await world.db.scalars(select(GitHubStatusAutomationRule))).all()
    for rule in rules:
        rule.target_branch = branch
    if not rules:
        await GitHubStatusAutomationService(world.db).create_rule(GitHubStatusAutomationRuleCreate(
            name="Implement on merge", github_event_type="github_pr_merged", enabled=True, from_status="active",
            target_status="resolved", target_branch=branch, project_id=world.project.id))
    await world.db.commit()


@pytest.mark.parametrize("accepted", ["11:05", None], ids=["accepted", "not-accepted"])
async def test_a_later_target_branch_rewrites_no_accepted_work(world, github, accepted):
    task, release = await merged(world, github, accepted=accepted)
    await merge_rule(world, "main")
    await world.deploy(release, MERGE, "11:30")
    await merge_rule(world, "stable")
    found = await evidence(world, task)
    if accepted:
        assert (found["merge"]["state"], found["deployment"]["state"]) == ("merged", "deployed")
    else:
        assert (found["merge"]["state"], found["post_merge_checks"], found["deployment"]["state"]) == (
            "wrong_target", None, "unknown")
    # No decision follows these words: the merge gate judges by today's branch, and elapsed times are read as before.
    assert (await merge_hold(world.db, await world.db.get(Task, task.id)))["reason"] == "wrong_target"
    await world.db.commit()
    plain = (await delivery_evidence(world.db, [task]))[task.id]
    assert plain.merge.state == "wrong_target"


async def test_two_tasks_of_one_pull_request_and_a_second_link(world, github):
    first = await world.delivered(start="09:40", end="09:50")
    second = await world.delivered(start="09:40", end="09:50")
    github.pull(merged="10:20")
    github.commits[39] = [github.commit(R1, "09:30")]
    await world.catch_up(first)
    assert (await evidence(world, first))["merge"]["state"] == "merged"
    assert (await evidence(world, second))["merge"]["state"] == "unknown"  # Nobody read its link.
    assert (await evidence(world, first))["other_pull_requests"] is None
    await world.link(first, 40)
    found = await evidence(world, first)
    assert (found["other_pull_requests"], found["submission"]["pull_request"].rsplit("/", 1)[1]) == (1, "39")


async def test_a_catch_up_after_closure_changes_no_status_or_acceptance(world, github):
    task, release = await merged(world, github)
    accepted = task.accepted_at, task.status
    on_merge(github, 1, conclusion="failure", workflow=ACCEPTANCE)
    await world.deploy(release, LATER, "11:30", "blocked")
    await world.catch_up(task)
    found = await evidence(world, task)
    assert (found["post_merge_checks"]["state"], found["review"]["state"]) == ("failure", "accepted")
    assert shown(found) == [("production", "failed", None)]
    assert (task.accepted_at, task.status) == accepted


async def test_a_check_list_that_github_cuts_proves_no_success_for_the_pull_request(world, github):
    task = await world.delivered()
    github.pull()
    # GitHub says it lists 101 runs; one page of 100 is read.
    github.failing[f"/commits/{R1}/check-runs"] = checks_answer(*[("completed", "success")] * 100, total=101)
    view = await world.catch_up(task)
    found = await evidence(world, task)
    assert (view["pull_requests"][0]["checks"]["state"], found["checks"]["state"], found["checks"]["total"]) == (
        "unknown", "unknown", 100)


@pytest.mark.parametrize("cut_by", ["github", "the catch-up's limit"])
@pytest.mark.parametrize("conclusion", ["success", "failure"])
async def test_a_cut_run_list_after_the_merge_proves_no_success(world, github, conclusion, cut_by):
    on_merge(github, 1, job(1, "10:21", "10:30"))
    task, _ = await merged(world, github)
    assert (await evidence(world, task))["post_merge_checks"]["state"] == "success"
    row = next(run for run in github.runs if run["id"] == 1)
    row["conclusion"] = conclusion
    if cut_by == "github":
        # A filtered list ends at GitHub's own limit, although it says that more runs exist.
        github.failing[f"{RUNS}?branch="] = httpx.Response(200, json={"total_count": 1500, "workflow_runs": [row]})
        github.failing[f"{RUNS}#2"] = httpx.Response(200, json={"total_count": 1500, "workflow_runs": []})
    else:
        # More pages than one catch-up reads, so it takes none of the list.
        github.failing[f"{RUNS}?branch="] = httpx.Response(200, json={"total_count": 5000, "workflow_runs": [row]})
        for page in range(2, MAX_FURTHER_READS + 2):
            github.failing[f"{RUNS}#{page}"] = github.failing[f"{RUNS}?branch="]
    await world.catch_up(task)
    found = (await evidence(world, task))["post_merge_checks"]
    # A failure that was read stays said.
    seen = conclusion == "failure" and cut_by == "github"
    assert (found["state"], found.get("counts") or {}) == (("failure", {"failure": 1}) if seen
                                                        else ("unknown", {"success": 1} if cut_by == "github" else {}))


async def test_a_demo_workspace_sends_github_nothing(world, github, monkeypatch):
    task, release = await merged(world, github)
    await world.deploy(release, LATER, "11:30", "blocked")
    before = await evidence(world, task)
    # The process setting itself, so that the product's own rule decides.
    monkeypatch.setattr(get_settings(), "workchord_demo_mode", True)
    github.sent()
    with pytest.raises(GitHubReadsDisabled) as refused:
        await world.catch_up(task)
    assert refused.value.cause == "demo"
    await world.db.rollback()
    await world.db.refresh(task)
    assert await evidence(world, task) == before
    await GitHubReconciliationService(world.db).view(task.id)
    await world.read(task)
    assert github.sent() == []


async def test_two_releases_with_one_environment_each_are_read_apart(world, github):
    task, first = await merged(world, github, environment="production")
    second = await world.release(task, environment="staging")
    await world.deploy(first, MERGE, "11:30", "blocked", environment="production")
    await world.deploy(second, MERGE, "11:40", environment="staging")
    # Each release names one environment, so the other one it deploys to says nothing about the task.
    await world.deploy(first, MERGE, "11:50", environment="preview")
    await world.deploy(second, MERGE, "11:55", "blocked", environment="preview")
    assert shown(await evidence(world, task)) == [("production", "failed", None), ("staging", "deployed", None)]


async def test_a_catch_up_whose_reads_are_spent_compares_nothing_and_changes_no_word(world, github):
    task, release = await merged(world, github)
    await steps(world, github, task, release, "10:00 older accepted", "11:30 merge accepted", "read")
    await steps(world, github, task, release, "12:30 older accepted")
    before = shown(await evidence(world, task))
    # More new runs of the pull request's branch than one catch-up can read the jobs of.
    for number in range(100, 125):
        github.run(number, job(number, "10:00", "10:05"))
    github.sent()
    await world.catch_up(task)
    sent = github.sent()
    assert not [path for path in sent if "/compare/" in path]
    assert len(sent) <= len(TODAY) + MAX_FURTHER_READS
    assert shown(await evidence(world, task)) == before == [("production", "unknown", "earlier_revision")]
    await world.catch_up(task)  # The next one has reads left.
    assert await production(world, task) == ("rolled_back", None)
