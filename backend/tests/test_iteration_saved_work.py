"""What `deliver` says about tasks that wait in the recovery list, against a stand-in WorkChord and a real repository."""

import ast
from datetime import date, timedelta
import inspect
from itertools import product
import json
from pathlib import Path

import httpx
import pytest

from app.cli import iteration_recovery as recovery
from app.services import agent_work_service
from tests.support.saved_work import REVIEWER, WORKER, SavedWorld, said
from tests.test_iteration_delivery import fleet  # noqa: F401
from tests.test_iteration_release import commit, git


@pytest.fixture
def world(fleet):  # noqa: F811
    return SavedWorld(fleet)


def tomorrow(days=1):
    return (date.today() + timedelta(days=days)).isoformat()


# -- the list ----------------------------------------------------------------------------------------


def settle(coroutine):
    """Run a coroutine that waits for nothing."""
    try:
        coroutine.send(None)
    except StopIteration as done:
        return done.value
    raise AssertionError("It waited")


def test_each_set_of_recovery_codes_has_one_meaning():
    source = ast.parse(inspect.getsource(agent_work_service.AgentWorkService.list_recovery_tasks).strip())
    named = {call.args[0].value for call in ast.walk(source) if isinstance(call, ast.Call) and getattr(call.func, "attr", "") == "append"
             and getattr(getattr(call.func, "value", None), "id", "") == "codes"}
    assert named | {recovery.WAITING} == recovery.KNOWN_CODES
    names, seen = sorted(recovery.KNOWN_CODES), set()
    for bits in range(1 << len(names)):
        codes = {name for place, name in enumerate(names) if bits >> place & 1}
        for handoff, saved in product((None, {"owner_role": "pm"}), (None, {"run_id": 1})):
            value = recovery.classify(codes, handoff, saved)
            seen.add(value)
            assert (value == "verification_live") is (recovery.REVIEWED in codes)
            assert (value == recovery.GOOD) is (codes == {recovery.WAITING} and bool(saved) and not handoff)
            before = codes & {recovery.REVIEWED, recovery.RESOLVED, recovery.WAITING} or handoff
            # Nothing is left to release when WorkChord gives this signal, whatever other codes come with it.
            assert (value == "not_sealed") is ("pending_recovery_signal" in codes and not before)
            assert (value == "ended") is (bool(codes & recovery.ENDED) and "pending_recovery_signal" not in codes and not before)
    assert seen == {recovery.GOOD, "verification_live", "rework", "resolved_live", "ended", "not_sealed", "other_code"}
    # What WorkChord gives for an attempt that was released without a seal, and for one that its worker ended.
    for codes in ({"active_execution_inconsistent", "pending_recovery_signal", "released_without_owner"},
                  {"active_execution_inconsistent", "pending_recovery_signal"}):
        assert recovery.classify(codes, None, None) == "not_sealed"
    assert recovery.classify({"a_new_code"}, None, None) == "other_code"
    assert recovery.classify({"a_new_code", *recovery.RELEASED}, None, None) == "other_code"


def test_each_combination_of_facts_has_one_line():
    """The first fact that is not good decides. The later ones are not read, so each combination of them is covered."""
    assert len(recovery.TABLE) == len(recovery.LINES) and all(line.value != recovery.GOOD for line in recovery.LINES)
    values, met = {fact: [line.value for line in recovery.LINES if line.fact == fact] for fact in recovery.FACTS}, []

    def reader(place=None, value=None):
        async def read(fact):
            number = recovery.FACTS.index(fact)
            assert place is None or number <= place, "A fact behind the deciding one was read"
            return recovery.Finding(value if number == place else recovery.GOOD)
        return read

    for place, fact in enumerate(recovery.FACTS):
        for value in values[fact]:
            line, found = settle(recovery.first_line(reader(place, value)))
            assert (line.fact, line.value, found.value) == (fact, value, value)
            met.append(line)
    assert met == list(recovery.LINES) and settle(recovery.first_line(reader())) is None


# -- entries without saved work ------------------------------------------------------------------------


@pytest.mark.parametrize("codes,facts,action,owner,when", [
    (["live_verification_assignment_present"], {}, "finish_verification", "pm", "When the verification has ended or was canceled"),
    (["rework_worker_mismatch"], {"rework_handoff": {"owner_role": "pm", "owner_actor_id": 15, "reason_codes": ["rework_worker_mismatch"]}},
     "follow_rework", "pm", "When the named reasons are gone"),
    (["resolved_execution_inconsistent"], {}, "requeue_by_hand", "pm", "Now"),
    (["a_new_code"], {}, "reconcile", "pm", "When the recovery state is clear"),
    (["active_execution_inconsistent", "claim_missing_expired_or_unauthorized"], {}, "release_attempt", "pm", "Now"),
    (["execution_interrupted"], {}, "release_attempt", "pm", "Now"),
    (["pending_recovery_signal", "released_without_owner"], {}, "requeue_by_hand", "pm", "Now"),
])
def test_an_entry_without_saved_work_names_who_acts(world, codes, facts, action, owner, when):
    world.save()
    world.tasks[41]["retained_work"] = None
    world.list_entry(41, codes, **facts)
    code, _, rows = world.run()
    row = rows[41]
    assert code == 2 and said(row) == (action, owner) and row["next_owner"]["actor_id"] == 15
    assert (row["retry_at"], row["retry_when"]) == (None, when)
    assert codes[0] in row["blocker"] and world.writes == []
    assert ("No saved work is proven" in row["blocker"]) is (action == "release_attempt")


def test_a_host_with_a_waiting_task_is_no_longer_complete(world):
    code, result, rows = world.run()
    assert (code, result["action"], rows, result["retained"]) == (0, "complete", {}, [])
    world.save()
    world.tasks[41]["retained_work"] = None
    world.list_entry(41, ["claim_missing_expired_or_unauthorized"])
    code, result, rows = world.run()
    assert (code, result["action"], said(rows[41])) == (2, "waiting", ("release_attempt", "pm"))


def test_a_pm_without_the_right_to_read_changes_nothing(world):
    world.save()
    world.scopes.remove("recovery:read")
    code, result, _ = world.run()
    assert (code, result["action"]) == (0, "complete") and "retained" not in result
    assert result["recovery"]["state"] == "not_read" and result["recovery"]["owner"] == "operator"
    assert ("GET", "/agent/recovery") not in world.asked


@pytest.mark.parametrize("case", ["second page", "no object"])
def test_an_unreadable_list_is_one_row_and_never_a_part_of_it(world, case):
    for number in range(41, 41 + (60 if case == "second page" else 1)):
        world.save(number, commit="c" * 40)

    def answer(request, path):
        if path != "/agent/recovery" or case == "second page" and "cursor" not in request.url.params:
            return None
        return httpx.Response(500, json={}) if case == "second page" else httpx.Response(200, json=[])

    world.hooks.append(answer)
    world.host.task_journal()
    code, result, rows = world.run()
    assert code == 2 and set(rows) == {None} and said(rows[None]) == ("retry_readback", "coordinator")
    assert rows[None]["retry_when"] == "In the next pass" and result["deliveries"][0]["next_action"] == "deliver_release"


def test_an_entry_without_a_field_hides_no_other(world):
    world.save(41)
    world.save(42)
    del world.tasks[42]["retained_work"]["estimate_state"]
    _, _, rows = world.run()
    assert said(rows[42]) == ("reconcile", "pm") and said(rows[41]) == ("authorize_recovery", "pm")


# -- saved work, fact by fact ----------------------------------------------------------------------------


def test_everything_proven_ends_with_a_proposal(world):
    head = world.save()
    code, _, rows = world.run()
    row = rows[41]
    assert code == 2 and said(row) == ("authorize_recovery", "pm") and world.writes == []
    assert row["proposal"] == {
        "action": "workchord.recovery.requeue", "instance": "http://127.0.0.1:9", "project_id": 9, "task_id": 41, "task_version": 5,
        "run_id": 1041, "commit": head, "assessment_id": world.assessments[41][0]["id"], "actor_id": WORKER, "model": "worker",
        "reviewer_profile_id": 27, "runtime": "desk", "checkout": "clean", "branch": None, "pull_request": None,
        "conflicts": []}
    assert row["saved"] == {"run_id": 1041, "actor_id": WORKER, "remaining_hours": 1.25, "commit": head, "commit_from": "seal",
                            "branch": None}
    assert row["target"] == "current"
    world.move_target()
    row = world.step()
    assert said(row) == ("authorize_recovery", "pm") and row["target"] == "moved"


@pytest.mark.parametrize("saved,action,when,text", [
    ({"kind": "draft", "evidence_revision": "d" * 64}, "requeue_by_hand", "Now", "nothing can be compared"),
    ({"kind": "unclassified", "evidence_revision": None, "estimate_state": "never_reviewed"}, "review_saved_work",
     "When the estimate is recorded", "never_reviewed"),
    ({"evidence_revision": "e" * 64}, "requeue_by_hand", "Now", "no 40-digit commit"),
    ({"estimate_state": "review_required", "review_reason": "basis_changed", "previous_hours": 3.5}, "review_saved_work",
     "When the estimate is recorded", "basis_changed; 3.5 hours were recorded"),
])
def test_an_estimate_that_proves_no_commit_holds(world, saved, action, when, text):
    world.save(**saved)
    row = world.step()
    assert said(row) == (action, "pm") and row["retry_when"] == when and text in row["blocker"]


@pytest.mark.parametrize("seal,action", [
    (["https://github.com/acme/demo/commit/" + "a" * 40], "review_saved_work"),
    (["https://github.com/else/where/commit/{head}"], "review_saved_work"),
    ([], "authorize_recovery"),
])
def test_the_seal_has_to_list_the_commit_or_none(world, seal, action):
    _, head = world.branch("work-41")
    world.save(commit=head, seal=[url.format(head=head) for url in seal])
    row = world.step()
    assert said(row) == (action, "pm")
    if not seal:
        assert row["saved"]["commit_from"] == "estimate"


@pytest.mark.parametrize("field,value", [("status", "running"), ("task_id", 40), ("claim_generation", 2), ("actor_id", 18)])
def test_a_run_that_differs_from_its_seal_holds(world, field, value):
    world.save()
    world.runs[1041][field] = value
    row = world.step()
    assert said(row) == ("reconcile", "operator") and "requeues the task by hand" in row["blocker"]


def test_an_unreadable_run_is_read_again_in_the_next_pass(world):
    world.save()
    world.hooks.append(lambda request, path: httpx.Response(503) if path == "/agent/runs/1041" else None)
    row = world.step()
    assert said(row) == ("retry_readback", "coordinator") and row["retry_when"] == "In the next pass"


def test_changes_beside_the_commit_hold(world):
    world.save()
    index = Path(git(world.tree, "rev-parse", "--path-format=absolute", "--git-path", "index"))
    (world.tree / "work-41.txt").write_text("changed")
    assert said(world.step()) == ("settle_changes", "pm")
    git(world.tree, "checkout", "-q", "--", ".")
    before = index.read_bytes()
    (world.tree / "left.txt").write_text("untracked")
    row = world.step()
    assert said(row) == ("settle_changes", "pm") and row["retry_when"] == "When the worktree is clean"
    assert index.read_bytes() == before
    (world.tree / "left.txt").unlink()
    other, _ = world.branch("elsewhere")
    (other / "left.txt").write_text("untracked")
    assert said(world.step()) == ("authorize_recovery", "pm")


def test_a_commit_or_repository_that_is_not_here_holds(world):
    world.save(commit="c" * 40)
    row = world.step()
    assert said(row) == ("restore_commit", "host owner") and "c" * 40 in row["blocker"]
    assert row["retry_when"] == "When the commit is in this repository"
    real = recovery.Checkout._ask
    world.fleet.monkeypatch.setattr(recovery.Checkout, "_ask", lambda self, *args, **options: real(
        recovery.Checkout(world.host.home, "origin"), *args, answers=(0,)))
    row = world.step()
    assert said(row) == ("restore_checkout", "host owner") and row["retry_when"] == "In the next pass"


def test_a_commit_on_the_target_or_below_newer_ones_holds(world):
    head = world.save()
    git(world.root, "push", "-q", str(world.bare), f"{head}:refs/heads/main")
    row = world.step()
    assert said(row) == ("requeue_by_hand", "pm") and "without `run`" in row["blocker"]


def test_newer_commits_have_to_be_moved_aside(world):
    head = world.save()
    newer = commit(world.tree, "later.txt")
    row = world.step()
    assert said(row) == ("settle_branch", "pm") and "work-41" in row["blocker"] and head in row["blocker"]
    # An estimate for the newer commit leads to the seal, and back to the same advice.
    world.tasks[41]["retained_work"]["evidence_revision"] = newer
    assert said(world.step()) == ("review_saved_work", "pm")
    world.tasks[41]["retained_work"]["evidence_revision"] = head
    assert said(world.step()) == ("settle_branch", "pm")
    # Another branch that ends at the commit is enough.
    git(world.root, "branch", "kept", head)
    assert said(world.step()) == ("authorize_recovery", "pm")
    git(world.root, "branch", "-D", "kept")
    git(world.root, "branch", "aside", newer)
    git(world.tree, "reset", "-q", "--hard", head)
    assert said(world.step()) == ("authorize_recovery", "pm")


def test_newer_commits_at_the_remote_count_too(world):
    head = world.save()
    commit(world.tree, "later.txt")
    world.publish("work-41")
    git(world.tree, "checkout", "-q", "--detach", head)
    git(world.root, "branch", "-D", "work-41")
    world.link(41, "branch", branch="work-41")
    row = world.step()
    assert said(row) == ("settle_branch", "pm") and "work-41" in row["blocker"]


def remote_case(world, case):
    """The remote as the ended attempt, or somebody after it, left it."""
    tree, first = world.branch("work-41", "one.txt")
    head = commit(tree, "two.txt")
    world.save(commit=head)
    linked = 41 if case[0] != "unlinked" else None
    if case[1] == "draft":
        world.publish("work-41")
        world.pull(7, "work-41", head, link=linked)
    elif case[1] == "earlier":
        world.publish("work-41", first)
        world.pull(7, "work-41", first, link=linked)
    elif case[1] == "other line":
        _, other = world.branch("side")
        world.publish("work-41", other)
        world.pull(7, "work-41", other, link=linked)
    elif case[1] == "closed":
        world.pull(7, "work-41", head, state="CLOSED", link=linked)
    elif case[1] == "two":
        world.publish("work-41")
        world.pull(7, "work-41", head, link=linked)
        world.pull(8, "work-41", head, link=linked)
    elif case[1] == "ready":
        world.publish("work-41")
        world.pull(7, "work-41", head, draft=False, link=linked)
    elif case[1] == "merged":
        world.pull(7, "work-41", head, state="MERGED", link=linked)
    elif case[1] == "squashed":
        git(world.fleet.world.repo, "fetch", "-q", str(world.root), head)
        git(world.fleet.world.repo, "merge", "-q", "--squash", head)
        git(world.fleet.world.repo, "commit", "-q", "-m", "Squash")
        git(world.fleet.world.repo, "push", "-q", "origin", "main")
        git(world.root, "fetch", "-q", str(world.bare), "main")
        world.pull(7, "work-41", head, state="MERGED", link=linked)
    elif case[1] == "merged earlier":
        world.pull(7, case[2], first, state="MERGED", draft=False, link=linked)
    elif case[1] == "unknown head":
        world.publish("work-41", first)
        world.pull(7, "work-41", "9" * 40, link=linked)
        read = world.provider.remote_head
        world.provider.remote_head = lambda root, record: "9" * 40 if record["branch"] == "work-41" else read(root, record)
    elif case[1] == "two branches":
        world.publish("work-41")
        world.publish("before", first)
        world.link(41, "branch", branch="before")
        world.link(41, "branch", branch="work-41")


@pytest.mark.parametrize("case,action", [
    (("linked", "draft"), "authorize_recovery"),
    (("linked", "earlier"), "authorize_recovery"),
    (("linked", "other line"), "reconcile_pull_request"),
    (("linked", "closed"), "reconcile_pull_request"),
    (("linked", "two"), "reconcile_pull_request"),
    (("linked", "ready"), "reconcile_pull_request"),
    (("linked", "merged"), "requeue_by_hand"),
    (("linked", "squashed"), "requeue_by_hand"),
    (("linked", "merged earlier", "before"), "authorize_recovery"),
    (("linked", "unknown head"), "reconcile_pull_request"),
    (("unlinked", "closed"), "reconcile_pull_request"),
    (("unlinked", "ready"), "reconcile_pull_request"),
    (("unlinked", "draft"), "authorize_recovery"),
    (("unlinked", "merged earlier", "work-41"), "reconcile_pull_request"),
    (("linked", "two branches"), "reconcile_pull_request"),
], ids=lambda value: " ".join(value) if isinstance(value, tuple) else value)
def test_the_branch_and_its_pull_requests(world, case, action):
    remote_case(world, case)
    row = world.step()
    assert said(row) == (action, "pm"), row
    if action == "reconcile_pull_request":
        assert " at " in row["blocker"] and "work-41" in row["blocker"]
        assert "request 7 " in row["blocker"] or case[1] == "two branches"
        assert row["retry_when"] == "When the branch and its pull request are settled"
    if case[1] in ("draft", "earlier"):
        assert row["pull_request"] == 7 and row["saved"]["branch"] == "work-41"


@pytest.mark.parametrize("name", ["current_base", "default_branch", "remote_head", "pull_requests"])
def test_an_unreadable_remote_is_read_again_in_the_next_pass(world, name):
    world.save()
    world.unreadable.add(name)
    row = world.step()
    assert said(row) == ("retry_readback", "coordinator") and row["retry_when"] == "In the next pass"


def test_the_repository_profile_names_the_target(world):
    world.save()
    world.unreadable.add("default_branch")
    folder = world.root / ".workchord"
    folder.mkdir()
    (folder / "repository.toml").write_text('base_branch = "main"\n')
    assert said(world.step()) == ("authorize_recovery", "pm")


# -- the task, its plan and the people --------------------------------------------------------------------


def test_a_blocked_task_holds(world):
    world.save()
    world.tasks[41]["blocked_reason"] = "Waiting for a decision"
    row = world.step()
    assert said(row) == ("resolve_task_blockers", "pm") and row["retry_when"] == "When the task is no longer blocked"


def test_an_open_prerequisite_is_named(world):
    world.save()
    world.tasks[41].update(dependencies=[1, 3], agent_readiness={"start_ready": False, "blocker_codes": ["labels", "dependencies"]})
    row = world.step()
    assert said(row) == ("wait_prerequisite", "pm") and row["blocker"] == "The task waits for task 3" and row["retry_at"] is None
    world.tasks[41].update(agent_readiness={"start_ready": False, "blocker_codes": ["labels"]})
    world.edges[41] = [{"kind": "task", "target_id": 3, "ready": True}, {
        "kind": "task", "target_id": 1, "ready": False, "reason": "provider_merge_not_confirmed", "hold": {"next_owner": "reviewer"}}]
    row = world.step()
    assert said(row) == ("wait_prerequisite", "reviewer") and "task 1 (provider_merge_not_confirmed)" in row["blocker"]


@pytest.mark.parametrize("change,action,owner,at", [
    (lambda w: w.project.update(status="on_hold"), "check_project", "pm", None),
    (lambda w: w.iteration.update(closed_on="2026-01-01"), "check_iteration", "pm", None),
    (lambda w: w.iteration.update(start_date=tomorrow(9)), "outside_iteration", "pm", tomorrow(9)),
    (lambda w: w.tasks[41].update(min_start_date=tomorrow()), "resolve_task_blockers", "pm", tomorrow()),
    (lambda w: w.views["/agent/capabilities"]["model_aware_routing"].update(configured_mode="enforced", effective_mode="enforced"),
     "check_routing_contract", "operator", None),
], ids=["project", "closed", "early", "start date", "routing"])
def test_plan_and_dates_are_checked(world, change, action, owner, at):
    world.save()
    change(world)
    row = world.step()
    assert said(row) == (action, owner) and row["retry_at"] == at and row["blocker"] and world.writes == []


@pytest.mark.parametrize("change,action,owner", [
    (lambda w: w.tasks[41].update(waiting_on=["owner"]), "await_owner_approval", "owner"),
    (lambda w: w.assessments[41][0].update(task_version=4), "refresh_assessment", "pm"),
    (lambda w: w.views["/agent/planning/iterations/9/readiness"].update(risk_count=1), "review_plan", "pm"),
    (lambda w: w.actor(WORKER).update(queued_assignments=1), "finish_current_work", "worker"),
    (lambda w: w.member(REVIEWER).update(last_seen_at="2026-01-01T00:00:00+00:00"), "reconnect_runtime", "verifier"),
    (lambda w: w.tasks[41].update(feasibility_codes=["required_skill_missing"]), "check_independent_reviewer", "verifier"),
    (lambda w: w.tasks[41].update(feasibility_codes=["reviewer_profile_mismatch"]), "check_routing_independence", "verifier"),
], ids=["approval", "assessment", "plan", "worker busy", "reviewer away", "reviewer skill", "other reviewer"])
def test_a_failed_check_keeps_its_reason_and_owner(world, change, action, owner):
    world.save()
    change(world)
    row = world.step()
    assert said(row) == (action, owner) and row["retry_at"] is None and row["retry_when"] == "When the check passes" and row["blocker"]
    assert ("keeps the reviewer profile of the first assignment" in row["blocker"]) is (
        world.tasks[41].get("feasibility_codes") == ["reviewer_profile_mismatch"])


def test_other_work_of_the_team_does_not_hold(world):
    world.save()
    world.add_worker(18)
    world.actor(18).update(running_runs=1)
    assert said(world.step()) == ("authorize_recovery", "pm")


@pytest.mark.parametrize("change,at,when", [
    (lambda row: row.update(available_units="0", status="available", observation={"state": "exhausted", "expires_at": "2099-01-05T00:00:00Z"}),
     "2099-01-05T00:00:00Z", "When the limit ends"),
    (lambda row: row.update(observation={"state": "paused", "expires_at": "2099-01-02T00:00:00Z"}), "2099-01-02T00:00:00Z", "When the limit ends"),
    (lambda row: row.update(observation={"state": "reset", "expires_at": None}), None, "After a new reading of the quota"),
], ids=["week", "session", "after a session"])
def test_a_limit_names_its_end_or_a_new_reading(world, change, at, when):
    world.save()
    change(world.capacity[WORKER])
    row = world.step()
    assert row["next_owner"]["role"] == "worker" and (row["retry_at"], row["retry_when"]) == (at, when) and row["blocker"]


def test_an_old_journal_names_the_same_step(world):
    world.save(1, commit=world.branch("work-1")[1])
    world.host.task_journal(stage="prepared")
    world.fleet.run_state("canceled")
    code, result, rows = world.run()
    entry, = result["deliveries"]
    assert code == 2 and said(entry) == said(rows[1]) == ("authorize_recovery", "pm")
    assert entry["blocker"] == rows[1]["blocker"] and entry["retry_when"] == rows[1]["retry_when"]


def test_what_a_pass_shows_holds_no_path(world):
    world.save()
    _, result, _ = world.run()
    assert str(world.host.home) not in json.dumps(result, ensure_ascii=False)
