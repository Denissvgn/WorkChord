"""How `run` continues saved work: which candidate it takes, and how it moves the branch of the ended attempt forward."""

import json

import pytest

from tests.support.live_saved_work import URL, live_world
from tests.test_iteration_publish import qualification_store  # noqa: F401
from tests.test_iteration_release import commit, git
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

pytestmark = [pytest.mark.usefixtures("deployed_agent_skill_release"), pytest.mark.sqlite,
              pytest.mark.parametrize("db_session_factory", ["sqlite"], indirect=True)]
SUBMITTED = "Worker fulfillment verified"


@pytest.fixture
async def world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys):  # noqa: F811
    async with live_world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys) as world:
        yield world


def merge_target(world, tree):
    """The candidate after the target has moved: the saved commit with the new target merged into it."""
    world.move_target()
    git(tree, "merge", "-q", "--no-edit", "main")
    return git(tree, "rev-parse", "HEAD")


def left(world):
    """What the provider holds after a run."""
    return len(world.github.pushes), [pull["number"] for pull in world.github.pulls]


@pytest.mark.parametrize("case,pushes,pulls", [
    ("nothing", 1, [70]), ("saved commit", 0, [7]), ("moved target", 1, [7]), ("earlier commit", 1, [7]), ("no pull request", 1, [70])])
async def test_the_ended_attempts_branch_goes_on(world, case, pushes, pulls):
    tree, first = world.branch("work", "one.md")
    saved = commit(tree, "two.md", "two\n") if case == "earlier commit" else first
    if case != "nothing":
        world.publish("work", first)
        if case != "no pull request":
            world.github.open("work")
    begun = await world.begin_recovery(saved, None if case == "nothing" else "work")
    candidate = merge_target(world, tree) if case in ("moved target", "no pull request") else saved
    if case == "moved target":
        # GitHub still names the old target for the draft.
        assert world.github.pulls[0]["baseRefOid"] != world.github.ref("main")
    held, journal = await world.publish_run(begun, tree)
    assert SUBMITTED in str(held), held
    assert left(world) == (pushes, pulls) and world.github.ref("work") == candidate == world.github.pulls[0]["headRefOid"]
    assert journal["supervisor"]["resumed_from"] == {"run_id": 1, "commit": saved, "branch": None if case == "nothing" else "work"}
    run = await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}")
    assert (run["status"], run["pr_url"], run["commit_url"]) == ("succeeded", f"{URL}/pull/{pulls[0]}", f"{URL}/commit/{candidate}")


async def test_a_linked_branch_goes_on_beside_another_published_one(world):
    _, saved = await world.save()
    git(world.checkout, "branch", "other-task", saved)
    for name, number in (("work", 7), ("other-task", 9)):
        world.publish(name)
        world.github.open(name, number=number)
    draft = dict(world.github.pulls[1])
    await world.link("tree/work")
    row = await world.step()
    assert (row["proposal"]["branch"], row["proposal"]["pull_request"]) == ("work", 7)
    assert (await world.step(*await world.decide()))["next_action"] == "begin_attempt"
    begun = await world.begin()
    other = world.root / "tree-other"
    git(world.checkout, "worktree", "add", "-q", str(other), "other-task")
    candidate = merge_target(world, world.tree)
    git(other, "merge", "-q", "--no-edit", "main")
    held, _ = await world.publish_run(begun, other)
    assert "continues branch work" in str(held) and left(world) == (0, [7, 9])
    held, journal = await world.publish_run(begun, world.tree, journal=world.root / "second.json")
    assert SUBMITTED in str(held), held
    assert left(world) == (1, [7, 9]) and journal["pr"]["number"] == 7 and world.github.ref("work") == candidate
    assert (await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}"))["pr_url"] == f"{URL}/pull/7"
    assert world.github.ref("other-task") == saved and world.github.pulls[1] == draft


@pytest.mark.parametrize("case", ["new start", "squash", "rebase", "not here"])
async def test_a_candidate_without_the_saved_commit_is_not_published(world, case):
    tree, saved = world.branch("work", "one.md")
    if case == "not here":
        candidate_tree, saved = tree, "c" * 40
    elif case == "rebase":
        world.move_target()
        candidate_tree, _ = world.branch("again", "other.md")
        git(candidate_tree, "reset", "-q", "--hard", "main")
        git(candidate_tree, "cherry-pick", saved)
    else:
        candidate_tree, _ = world.branch("again", "one.md")
    begun = await world.begin_recovery(saved, None, run=77)
    held, journal = await world.publish_run(begun, candidate_tree)
    assert saved in str(held) and left(world) == (0, [])
    assert ("Fetch it" in str(held)) is (case == "not here") and ("run 77" in str(held)) is (case != "not here")
    assert case == "not here" or "Merge that commit into the candidate" in str(held) and "requeues the task by hand" in str(held)
    state = journal["supervisor"]
    assert state["next_owner"]["role"] == "coordinator" and state["recheck"]["action"] == "reconcile_publication"
    assert (await world.task())["status"] == "active"


@pytest.mark.parametrize("facts", [
    {"queue_class": "normal", "event": False}, {"queue_class": "rework", "event": False}, {"reason": "Start again"},
    {"reason": "Start again", "estimate_state": "review_required"}, {"reason": "Start again", "kind": "draft"}, {"kind": None},
], ids=["ordinary", "rework", "by hand", "by hand, old estimate", "by hand, draft", "fixed line without saved work"])
async def test_other_assignments_are_published_as_before(world, facts):
    tree, _ = world.branch("again")
    begun = await world.begin_recovery("c" * 40, "elsewhere", **facts)
    held, journal = await world.publish_run(begun, tree)
    assert SUBMITTED in str(held), held
    assert "resumed_from" not in journal["supervisor"] and left(world) == (1, [70])
    assert [path for _, path in world.requests].count(f"/api/agent/tasks/{world.task_id}/context") == 1


@pytest.mark.parametrize("case,text", [
    ("ahead", "Remote branch"), ("other line", "Remote branch"), ("unknown", "Remote branch"), ("ready", "required draft state"),
    ("not resumed", "Remote branch"), ("no branch named", "Remote branch"), ("another branch", "continues branch work"), ("new branch", "continues branch work")])
async def test_any_other_remote_head_holds_before_the_push(world, case, text):
    tree, saved = world.branch("work", "one.md")
    target, facts, named = tree, {}, "work"
    world.publish("work")
    if case == "ahead":
        later = commit(tree, "later.md", "later\n")
        world.publish("work", later)
        git(tree, "reset", "-q", "--hard", saved)
    elif case == "other line":
        _, other = world.branch("side")
        world.publish("work", f"+{other}")
    elif case == "unknown":
        fresh = world.root / "elsewhere"
        git(world.root, "clone", "-q", "-b", "work", str(world.bare), str(fresh))
        for name in ("user.email", "user.name"):
            git(fresh, "config", name, "x@example.test")
        commit(fresh, "remote.md", "remote\n")
        git(fresh, "push", "-q", "origin", "work")
    elif case == "not resumed":
        facts, _ = {"queue_class": "normal", "event": False}, merge_target(world, tree)
    elif case in ("ready", "no branch named"):
        # The branch could be moved forward, but its pull request is no draft, or the requeue knew of no such branch.
        named = "work" if case == "ready" else None
        merge_target(world, tree)
    elif case in ("another branch", "new branch"):
        target, _ = world.branch("stacked", "mine.md", start=saved)
        if case == "another branch":
            world.publish("stacked", saved)
    draft = world.github.open("work")
    draft["isDraft"] = case != "ready"
    heads = {name: world.github.ref(name) for name in ("work", "stacked")}
    begun = await world.begin_recovery(saved, named, **facts)
    held, journal = await world.publish_run(begun, target)
    assert text in str(held), held
    assert left(world) == (0, [7]) and {name: world.github.ref(name) for name in heads} == heads
    # An attempt that resumes nothing keeps the line it had before, from the provider's own check.
    assert journal["supervisor"]["recheck"]["action"] == ("reconcile" if case == "not resumed" else "reconcile_publication")
    assert journal["supervisor"]["next_owner"]["role"] == "coordinator"
    assert (await world.task())["status"] == "active"


@pytest.mark.parametrize("lost", ["request", "answer", "late"])
async def test_an_interrupted_push_is_finished_once(world, lost):
    tree, saved = world.branch("work", "one.md")
    world.publish("work")
    world.github.open("work")
    begun = await world.begin_recovery(saved, "work")
    candidate = merge_target(world, tree)
    if lost == "late":
        world.github.late_reads = 1
    else:
        world.github.lose_push = lost
    held, journal = await world.publish_run(begun, tree)
    assert SUBMITTED not in str(held)
    if lost == "late":
        assert journal["supervisor"]["recheck"]["action"] == "reconcile_publication"
        # What GitHub showed of the time before the push is not kept as the pull request of this candidate.
        assert journal["pr"] is None and "create_pr" not in journal["supervisor"]["operations"]
    held, journal = await world.publish_run(begun, tree, resume=True)
    assert SUBMITTED in str(held), held
    assert left(world) == (2 if lost == "request" else 1, [7]) and world.github.ref("work") == candidate
    assert journal["pr"]["number"] == 7


@pytest.mark.parametrize("facts,text,owner", [
    ({"event": False}, "names no requeue", "coordinator"), ({"assignment": 9999}, "names no requeue", "coordinator"), ({}, "read failed", "worker")])
async def test_a_recovery_without_its_history_holds_before_the_push(world, facts, text, owner):
    tree, saved = world.branch("work")
    begun = await world.begin_recovery(saved, None, **facts)
    if not facts:
        async def unread(request):
            import httpx
            return httpx.Response(503, json={}) if request.url.path.endswith("/context") else None
        world.stops.append(unread)
    held, journal = await world.publish_run(begun, tree)
    assert text in str(held) and left(world) == (0, []) and journal["supervisor"]["next_owner"]["role"] == owner
    assert (journal["supervisor"]["recheck"]["action"] == "retry_readback") is (owner == "worker")


@pytest.mark.parametrize("name", ["push", "pull request", "submit"])
async def test_a_lost_answer_repeats_nothing(world, name):
    tree, saved = world.branch("work")
    begun = await world.begin_recovery(saved, None)
    if name == "push":
        world.github.lose_push = "answer"
    elif name == "pull request":
        world.github.lose_create = True
    else:
        world.lose("submit", committed=True)
    held, _ = await world.publish_run(begun, tree)
    assert SUBMITTED not in str(held)
    held, journal = await world.publish_run(begun, tree, resume=True)
    assert SUBMITTED in str(held), held
    assert left(world) == (1, [70]) and len(await world.history("agent.work_submitted")) == 1
    operations = journal["supervisor"]["operations"]
    run = await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}")
    assert operations["push"]["receipt"]["head"] == world.github.ref("work") == saved
    assert operations["create_pr"]["receipt"]["url"] == run["pr_url"] and operations["submit"]["receipt"]["task_version"] == (
        await world.task())["version"]


async def test_a_lost_answer_to_the_begin_is_the_same_run(world):
    await world.save()
    await world.step(*await world.decide())
    begun = await world.begin()
    # The worker did not see the answer and asks for its work again.
    work = await world.call("worker", "GET", "/agent/me/work")
    assert work["state"] == "resume" and work["current"]["run"]["id"] == begun["run"]["id"]
    assert len(await world.history("agent.work_began")) == 2


@pytest.mark.parametrize("actor", ["worker", "second"])
async def test_the_claim_of_the_ended_attempt_opens_nothing(world, actor):
    run, saved = await world.save()
    files = world.packets(world.begun, world.tree)
    old = json.loads((files / "submission.json").read_text())
    if actor == "second":
        await world.replace_worker()
        await world.estimate(run, saved)
        await world.assess()
    row = await world.step(*await world.decide())
    assert row["next_action"] == "begin_attempt", row
    begun = await world.begin(actor)
    before = await world.task()
    # The ended attempt comes back with its claim, by itself and through its journal.
    fence = {key: value for key, value in old["fence"].items() if key != "task_id"}
    await world.call("worker", "POST", "/agent/me/work/renew", fence, status=409)
    await world.call("worker", "POST", "/agent/me/work/submit", {**fence, "summary": "Late", "evidence": {"checks": "none"},
                                                                 "observed_model": world.model("worker")}, status=409)
    path = world.root / f"run-{world.begun['run']['id']}" / "journal.json"
    held, journal = await world.publish_run(world.begun, world.tree)
    assert world.status(path, world.tree)["next_action"] == "recover_fence", held
    held, journal = await world.publish_run(world.begun, world.tree, resume=True)
    assert world.status(path, world.tree)["next_action"] == "recover_fence", held
    state = journal["supervisor"]
    assert state["next_owner"]["role"] == "pm", (held, state)
    assert left(world) == (0, []) and state["fence"]["state"] == "lost"
    after = await world.task()
    assert (after["version"], after["claimed_by"]["id"]) == (before["version"], before["claimed_by"]["id"])
    assert (await world.call("admin", "GET", f"/agent/runs/{begun['run']['id']}"))["status"] == "running" and run != begun["run"]["id"]
