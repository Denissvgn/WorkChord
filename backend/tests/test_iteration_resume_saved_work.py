"""How `deliver` resumes saved work with a decision, and how it goes on after a lost answer, against a stand-in WorkChord."""

from datetime import timedelta
import json
import sys

import httpx
import pytest

from app.cli import iteration_recovery as recovery
from app.cli.iteration_ci import digest, load_json
from app.cli.iteration_coordinator import Connection, Pause, activate, tick
from app.services.pm_harness_service import INSTALLATION_PREFIX
from app.utils.time import utc_now
from tests.support.host_names import toml
from tests.support.saved_work import RUNTIME, WORKER, SavedWorld, refusal, said
from tests.test_iteration_coordinator import workspace
from tests.test_iteration_delivery import fleet  # noqa: F401
from tests.test_iteration_release import commit, git


ALL = ["requeue", "routing-assessment", "routing-preview"]


@pytest.fixture
def world(fleet):  # noqa: F811
    return SavedWorld(fleet)


def lose(world, name, *, committed, times=1):
    """Lose the answer to a write: before WorkChord saw it, or after it was recorded."""
    left = [times]

    def hook(request, path):
        if request.method != "POST" or not path.endswith(name) or not left[0]:
            return None
        left[0] -= 1
        if committed:
            world.agent(path, request.url.params, json.loads(request.content), request)
        raise httpx.ReadTimeout("The answer was lost")

    world.hooks.append(hook)


def answer_once(world, name, response):
    left = [response]
    world.hooks.append(lambda request, path: left.pop() if left and request.method == "POST" and path.endswith(name) else None)


# -- one decision ---------------------------------------------------------------------------------------------


def test_a_decision_resumes_the_attempt_once(world):
    head = world.save()
    decision = world.decide()
    files = set(world.host.deliveries.rglob("*"))
    code, _, rows = world.run(*decision)
    row, assignment = rows[41], next(iter(world.assignments.values()))
    assert code == 2 and world.kinds() == ALL and said(row) == ("begin_attempt", "worker") and row["next_owner"]["actor_id"] == WORKER
    assert row["assignment_id"] == assignment["id"] and row["retry_when"] == "Now" and row["decision"] == "this"
    assert row["saved"] == {"run_id": 1041, "commit": head, "remaining_hours": 1.25, "branch": None}
    assert row["preview"] == world.events[41][-1]["payload"]["routing_preview_digest"]
    assert "publication needs its own authorization" in row["blocker"]
    packet = load_json(decision[1])
    first, _, rest = assignment["reason"].partition("\n")
    assert rest == "Finish the saved work"
    assert first == (f"Continue from commit {head} of run 1041 on no remote branch. Decision {digest(packet)}, "
                     f"assessment {packet['assessment_id']}, runtime {RUNTIME}.")
    # The carried assessment has the values of the one that the decision names.
    carried, named = world.assessments[41]
    assert carried["task_version"] == 6 and {**carried, "id": 0, "task_version": 0} == {**named, "id": 0, "task_version": 0}
    # Nothing is written again, and nothing was saved on the host.
    again = world.step(41, *decision)
    assert again["preview"] == row["preview"] and said(again) == said(row) and world.writes == []
    assert set(world.host.deliveries.rglob("*")) == files


@pytest.mark.parametrize("name,value,named", [
    ("task_version", 4, "task_version"), ("run_id", 7, "run_id"), ("commit", "c" * 40, "commit"), ("assessment_id", 1, "assessment_id"),
    ("actor_id", 18, "actor_id"), ("model", "other", "model"), ("reviewer_profile_id", 1, "reviewer_profile_id"), ("runtime", "", "runtime"),
    ("checkout", "not_seen", "checkout"), ("action", "github.pull_request.merge", "action"), ("authorized", False, "authorized"),
    ("conflicts", None, "conflicts"), ("decided_by", " ", "decided_by"), ("runtime", ..., "runtime"), ("authorized", "yes", "authorized"),
])
def test_one_wrong_value_makes_a_decision_not_current(world, name, value, named):
    world.save()
    row = world.step(41, *world.decide(**{name: value}))
    assert said(row) == ("authorize_recovery", "pm") and row["blocker"].endswith(f"It differs in {named}")
    assert row["retry_when"] == "When the decision is given" and row["proposal"]["task_version"] == 5 and world.writes == []


def test_two_decisions_for_one_task_hold(world):
    world.save()
    row = world.step(41, *world.decide(), *world.decide(name="second", reason="Also this"))
    assert said(row) == ("authorize_recovery", "pm") and "Two decisions" in row["blocker"] and world.writes == []


@pytest.mark.parametrize("change,owner", [({"instance": "https://else.example.test"}, "pm"), ({"project_id": 4}, "pm"), (None, "release approver")])
def test_a_decision_that_cannot_belong_here_stops_the_pass(world, change, owner):
    world.save()
    decision = world.file("decision", "{") if change is None else world.decide(**change)
    code, result, _ = world.run(*decision)
    held, = (check for check in result["checks"] if check["status"] != "ready")
    assert (code, result["reason"], held["owner"], held["check"]) == (2, "missing_prerequisites", owner, "decision: decision.json")
    assert not [call for call in world.asked if call[0] != "GET"]


@pytest.mark.parametrize("reason,taken", [("Продолжить, «без спешки»", True), ("я" * 2000, True), ("x" * 7900, False)])
def test_the_reason_is_stored_as_it_was_written(world, reason, taken):
    world.save()
    sent = []
    world.hooks.append(lambda request, path: sent.append(dict(request.headers)) if path.endswith("/requeue") else None)
    row = world.step(41, *world.decide(reason=reason))
    if taken:
        assert next(iter(world.assignments.values()))["reason"].split("\n", 1)[1] == reason
        assert not any(reason in value for value in sent[0].values())
    else:
        assert said(row) == ("authorize_recovery", "pm") and "reason may have" in row["blocker"] and world.writes == []


def test_a_checkout_that_nobody_sees_has_to_be_named(world):
    head = world.save()
    git(world.root, "worktree", "remove", str(world.tree))
    row = world.step(41, *world.decide(checkout="clean"))
    assert said(row) == ("authorize_recovery", "pm") and row["blocker"].endswith("checkout")
    row = world.step(41, *world.decide())
    assert said(row) == ("begin_attempt", "worker") and row["checkout"] == "not_seen" and row["saved"]["commit"] == head


def test_conflicts_with_the_target_have_to_be_named(world):
    tree, _ = world.branch("work-41", "shared.txt")
    (tree / "second.txt").write_text("mine")
    git(tree, "add", "second.txt")
    git(tree, "commit", "-q", "-m", "Second")
    world.save(commit=git(tree, "rev-parse", "HEAD"))
    world.move_target("shared.txt")
    state = git(world.root, "for-each-ref"), git(tree, "status", "--porcelain")
    for names in ([], ["other.txt"]):
        row = world.step(41, *world.decide(conflicts=names))
        assert said(row) == ("authorize_recovery", "pm") and "in shared.txt." in row["blocker"] and world.writes == []
    named = world.decide()
    assert load_json(named[1])["conflicts"] == ["shared.txt"]
    assert (git(world.root, "for-each-ref"), git(tree, "status", "--porcelain")) == state
    world.move_target("second.txt")
    row = world.step(41, *named)
    assert said(row) == ("authorize_recovery", "pm") and "in second.txt." in row["blocker"]
    assert said(world.step(41, *world.decide())) == ("begin_attempt", "worker")


# -- the runtime and the host -----------------------------------------------------------------------------------


def adapter(world, body):
    script = world.host.home / "adapter.py"
    script.write_text(body)
    world.host.write_profiles(stages='["plan", "execute", "merge", "deploy"]', runtimes=(
        f'[runtime.{RUNTIME}]\nresume = "session"\nargv = ["{sys.executable}", "{toml(script)}"]\n'))


@pytest.mark.parametrize("body,session,shown", [
    ('import json, sys; json.load(sys.stdin); print(json.dumps({"resumable": True}))', "private-session-7", "resumable"),
    ('print(\'{"resumable": false}\')', "private-session-7", "gone"),
    ("raise SystemExit(3)", "private-session-7", "gone"),
    (None, "private-session-7", None),
    ('print(\'{"resumable": true}\')', None, None),
], ids=["resumable", "gone", "fails", "queue", "no session"])
def test_the_session_of_the_runtime_changes_nothing_but_the_note(world, body, session, shown):
    head = world.save(session=session)
    world.private.append("private-session-7")
    if body:
        adapter(world, body)
    row = world.step(41, *world.decide())
    assert said(row) == ("begin_attempt", "worker") and row.get("session") == shown and row["saved"]["commit"] == head
    assert world.kinds() == ALL and "private-session-7" not in json.dumps(world.writes)


def test_another_runtime_is_recorded_and_needs_an_entry(world):
    world.save()
    decision = world.decide(runtime="cloud")
    row = world.step(41, *decision)
    assert said(row) == ("configure_runtime", "operator") and "[runtime.cloud]" in row["blocker"] and "name another runtime" in row["blocker"]
    assert world.writes == []
    world.host.write_profiles(stages='["plan", "execute", "merge", "deploy"]', runtimes='[runtime.cloud]\nresume = "queue"\n')
    before = dict(world.runs[1041])
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")
    assert "runtime cloud." in next(iter(world.assignments.values()))["reason"] and world.runs[1041] == before


def test_a_run_without_a_runtime_needs_one_in_the_decision(world):
    world.save(kind=None)
    row = world.step(41, *world.decide())
    assert said(row) == ("authorize_recovery", "pm") and row["blocker"].endswith("runtime") and row["proposal"]["runtime"] is None
    assert said(world.step(41, *world.decide(runtime=RUNTIME))) == ("begin_attempt", "worker")


@pytest.mark.parametrize("text,owner", [
    ("\nauthorized_stages", "instance profile owner"), ("\nrequested_stages", "instance profile owner"), (None, "host owner")])
def test_the_execute_stage_has_to_be_in_each_list(world, text, owner):
    world.save()
    world.host.task_journal()
    decision = world.decide()
    path = world.host.host if text is None else world.host.instance
    lines = path.read_text().split("\n")
    key = "authorized_stages" if text is None else text.strip()
    path.write_text("\n".join(line.replace('"execute", ', "") if line.startswith(key) else line for line in lines))
    _, result, rows = world.run(*decision)
    assert said(rows[41]) == ("authorize_execute", owner) and world.writes == []
    assert result["deliveries"][0]["next_action"] == "deliver_release"


def test_the_right_to_write_is_checked_before_the_requeue(world):
    world.save()
    decision = world.decide()
    world.scopes.remove("recovery:write")
    row = world.step(41, *decision)
    assert said(row) == ("restore_recovery_access", "operator") and "recovery:write" in row["blocker"] and world.writes == []
    world.scopes.append("recovery:write")
    # The right to plan is lost after the activation.
    world.hooks.append(lambda request, path: world.scopes.remove("planning:write") if path == "/agent/recovery"
                       and "planning:write" in world.scopes else None)
    row = world.step(41, *decision)
    assert said(row) == ("restore_recovery_access", "operator") and "planning:write" in row["blocker"] and world.writes == []
    # Without it from the start, the pass stops before its first write.
    code, result, _ = world.run(*decision)
    held, = (check for check in result["checks"] if check["status"] != "ready")
    assert (code, held["check"], held["owner"]) == (2, "WorkChord contract", "operator") and "planning:write" in held["reason"]
    assert not [call for call in world.asked if call[0] != "GET"]


# -- lost and refused answers ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("committed", [False, True])
def test_a_lost_answer_to_the_requeue_is_read_back(world, committed):
    world.save()
    decision = world.decide()
    lose(world, "/requeue", committed=committed)
    row = world.step(41, *decision)
    assert said(row) == ("retry_readback", "coordinator") and row["retry_when"] == "In the next pass"
    first = [write for write in world.writes if write[0].endswith("/requeue")]
    assert "routing-assessment" not in world.kinds()
    row = world.step(41, *decision)
    assert said(row) == ("begin_attempt", "worker") and row["decision"] == "this" and len(world.assignments) == 1
    assert world.kinds() == (ALL[1:] if committed else ALL)
    assert not committed or len(first) == 1


def test_a_repeated_requeue_is_the_same_request(world):
    world.save()
    decision, sent = world.decide(), []
    world.hooks.append(lambda request, path: sent.append((request.content, request.headers["Idempotency-Key"]))
                       if path.endswith("/requeue") else None)
    lose(world, "/requeue", committed=False)
    world.step(41, *decision)
    world.step(41, *decision)
    assert len(sent) == 2 and sent[0] == sent[1]


def test_another_host_goes_on_with_the_decision_alone(world):
    head = world.save()
    decision = world.decide()
    lose(world, "/requeue", committed=True)
    world.step(41, *decision)
    second = world.fleet.second
    git(second.checkout, "fetch", "-q", str(world.root), head)
    second.write_profiles(stages='["plan", "execute", "merge", "deploy"]', runtimes=f'[runtime.{RUNTIME}]\nresume = "queue"\n')
    _, _, rows = world.run(*decision, host=second)
    assert said(rows[41]) == ("begin_attempt", "worker") and world.kinds() == ALL[1:] and len(world.assignments) == 1


@pytest.mark.parametrize("response,action,owner,code", [
    (refusal(409, "task_version_conflict"), "retry_readback", "coordinator", "task_version_conflict"),
    (refusal(409, "agent_state_conflict"), "retry_readback", "coordinator", "agent_state_conflict"),
    (httpx.Response(500, json={}), "retry_readback", "coordinator", None),
    (refusal(401, "x"), "check_access", "operator", None),
    (refusal(403, "x"), "check_access", "operator", None),
    (refusal(400, "agent_validation_error"), "resolve_refusal", "pm", "HTTP 400 (agent_validation_error)"),
    (refusal(404, "agent_resource_not_found"), "resolve_refusal", "pm", "HTTP 404 (agent_resource_not_found)"),
    (httpx.Response(422, json={"detail": [{"msg": "a private text"}]}), "resolve_refusal", "pm", "HTTP 422 (no code)"),
    (refusal(409, "recovery_supervision_unavailable"), "resolve_refusal", "pm", "HTTP 409 (recovery_supervision_unavailable)"),
])
def test_a_refused_requeue_has_one_line_and_is_not_repeated(world, response, action, owner, code):
    world.save(41)
    world.save(42)
    world.tasks[42]["blocked_reason"] = "Waiting"
    decision = world.decide()
    sent = []
    world.hooks.append(lambda request, path: sent.append(path) if path.endswith("/requeue") else None)
    answer_once(world, "/requeue", response)
    _, _, rows = world.run(*decision)
    assert said(rows[41]) == (action, owner) and (code is None or code in rows[41]["blocker"]) and "private" not in rows[41]["blocker"]
    assert len(sent) == 1 and world.writes == [] and said(rows[42]) == ("resolve_task_blockers", "pm")
    # The decision was not used up.
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")


def test_an_answer_for_other_work_stops_further_requeues(world):
    world.save(41)
    world.save(42)
    world.add_worker(18)
    world.tasks[42]["routing_check"]["assignee_profile_id"] = 28
    decisions = (*world.decide(41), *world.decide(42, name="second"))
    answer_once(world, "/requeue", httpx.Response(200, json={"assignment": {"task_id": 41, "actor_id": 99, "queue_class": "recovery"}}))
    _, _, rows = world.run(*decisions)
    assert said(rows[41]) == ("reconcile", "operator") and said(rows[42]) == ("retry_readback", "coordinator")
    assert world.writes == [] and world.assignments == {}


def test_a_replaced_writer_sends_nothing(world):
    world.save()
    decision, reads = world.decide(), []

    def replace(request, path):
        # The writer changes when the second reading has begun.
        if path == "/agent/recovery":
            reads.append(path)
        if len(reads) == 2 and path == "/agent/me/pm-harnesses":
            seen = sum(call == ("GET", "/agent/tasks/41/reviewer-feasibility") for call in world.asked)
            if seen == 2:
                status = {**world.fleet.authority.status(), "generation": 99}
                return httpx.Response(200, json=status)
        return None

    world.hooks.append(replace)
    row = world.step(41, *decision)
    assert "no longer the confirmed writer (writer_changed)" in row["blocker"] and row["next_owner"]["role"] == "coordinator"
    assert row["retry_when"] == "In the next pass" and world.writes == []


@pytest.mark.parametrize("change,action,owner", [
    (lambda w: w.edit(41, priority=2), "refresh_assessment", "pm"),
    (lambda w: commit(w.tree, "later.txt"), "settle_branch", "pm"),
    (lambda w: w.actor(17).update(queue_revision=9), "refresh_selection", "pm"),
    (lambda w: w.pulls[0].update(headRefOid=w.other), "reconcile_pull_request", "pm"),
    (lambda w: w.move_target(), "refresh_selection", "pm"),
], ids=["priority", "branch", "reviewer queue", "draft", "target"])
def test_a_change_between_the_two_readings_stops_the_requeue(world, change, action, owner):
    head = world.save()
    world.publish("work-41")
    world.pull(7, "work-41", head, link=41)
    _, world.other = world.branch("side")
    decision, reads = world.decide(), []

    def second(request, path):
        if path == "/agent/recovery" and request.method == "GET":
            reads.append(path)
            if len(reads) == 2:
                change(world)
                if world.pulls[0]["headRefOid"] == world.other:
                    git(world.root, "push", "-q", "-f", str(world.bare), f"{world.other}:refs/heads/work-41")

    world.hooks.append(second)
    row = world.step(41, *decision)
    assert said(row) == (action, owner) and world.writes == []
    assert (row["retry_when"] == "In the next pass") is (action == "refresh_selection")


# -- after the requeue -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name,committed", [("routing-assessment", False), ("routing-assessment", True), ("routing-preview", False),
                                            ("routing-preview", True)])
def test_the_two_later_writes_are_read_back(world, name, committed):
    world.save()
    decision = world.decide()
    lose(world, name, committed=committed)
    row = world.step(41, *decision)
    assert said(row) == ("retry_readback", "coordinator") and row["retry_when"] == "In the next pass"
    row = world.step(41, *decision)
    assert said(row) == ("begin_attempt", "worker")
    previews = [event["payload"] for event in world.events[41] if event["title"] == "agent.routing.preview_recorded"]
    assert len(world.assessments[41]) == 2 and len(previews) == 1 and len(world.assignments) == 1
    assert row["preview"] == previews[0]["routing_preview_digest"]
    assert world.kinds() == {("routing-assessment", False): ALL[1:], ("routing-assessment", True): ALL[2:],
                             ("routing-preview", False): ALL[2:], ("routing-preview", True): []}[name, committed]


@pytest.mark.parametrize("name,response,action,owner,text", [
    ("routing-assessment", refusal(409, "routing_assessment_conflict"), "refresh_assessment", "pm", "HTTP 409 (routing_assessment_conflict)"),
    ("routing-assessment", refusal(403, "x"), "check_access", "operator", "assessment"),
    ("routing-preview", refusal(409, "routing_assessment_stale"), "review_routing_preview", "pm", "HTTP 409 (routing_assessment_stale)"),
    ("routing-preview", refusal(403, "x"), "check_access", "operator", "execution preview"),
])
def test_a_refused_later_write_has_its_line_and_the_assignment_stays(world, name, response, action, owner, text):
    world.save()
    decision = world.decide()
    answer_once(world, name, response)
    row = world.step(41, *decision)
    assignment, = world.assignments.values()
    assert said(row) == (action, owner) and text in row["blocker"] and assignment["state"] == "queued" and world.kinds()[0] == "requeue"
    world.step(41, *decision)
    assert "requeue" not in world.kinds()


def excluded(*rows, count=None):
    return {"excluded_candidates": [{"actor_id": actor, "model_binding_id": binding, "hard_blocker_codes": codes} for actor, binding, codes in rows],
            **({"excluded_candidate_count": count} if count else {})}


@pytest.mark.parametrize("facts,good", [
    ({"recommended_actor_id": 18}, True),
    ({"recommended_actor_id": 18, **excluded((17, 47, ["actor_role_incompatible"]), count=1)}, True),
    ({"recommended_actor_id": 18, **excluded((WORKER, 46, ["required_skill_missing"]), count=1)}, False),
    ({"recommended_actor_id": 18, **excluded((WORKER, 99, ["required_skill_missing"]), count=1)}, True),
    ({"recommended_actor_id": 18, **excluded((17, 47, ["actor_role_incompatible"]), count=20)}, False),
    ({"recommended_actor_id": WORKER, **excluded((17, 47, ["actor_role_incompatible"]), count=20)}, True),
    ({"recommended_actor_id": WORKER, "hard_blocker_codes": ["task_composite"]}, False),
], ids=["nobody excluded", "another excluded", "excluded", "another model", "list cut", "recommended", "blocked"])
def test_when_a_recorded_preview_is_good(facts, good):
    assert recovery._good_preview({"hard_blocker_codes": [], **facts}, WORKER, 46) is good


def test_a_worker_that_ranks_second_needs_one_preview(world):
    world.save()
    decision = world.decide()
    real = world.add_preview

    def second(task, body):
        answer = real(task, body)
        world.events[41][-1]["payload"]["recommended_actor_id"] = 18
        return answer

    world.fleet.monkeypatch.setattr(world, "add_preview", second)
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker") and world.writes == []


def test_a_refused_preview_is_asked_again_when_its_cause_is_gone(world):
    world.save()
    decision = world.decide()
    world.tasks[41]["preview_codes"] = ["required_skill_missing"]
    row = world.step(41, *decision)
    assert row["next_action"] == "review_routing_preview" and "required_skill_missing" in row["blocker"] and row["preview"] == "refused"
    world.tasks[41]["preview_codes"] = []
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker") and world.kinds() == ["routing-preview"]


def test_a_preview_is_asked_for_three_times_at_most(world):
    world.save()
    decision = world.decide()
    world.tasks[41]["preview_codes"] = ["required_skill_missing"]
    rows = [world.step(41, *decision) for _ in range(5)]
    previews = [event for event in world.events[41] if event["title"] == "agent.routing.preview_recorded"]
    assert len(previews) == 3 and said(rows[-1]) == said(rows[-2]) == ("review_routing_preview", "pm")
    assert "The PM reads the blockers" in rows[-1]["blocker"] and "required_skill_missing" in rows[-1]["blocker"]
    # A good preview that the PM asked for ends it.
    world.tasks[41]["preview_codes"] = []
    actor = world.actor(WORKER)
    world.add_preview(world.tasks[41], {"assessment_id": world.assessments[41][0]["id"], "expected_task_version": 6,
                                        "focus_actor_id": actor["id"], "focus_model_binding_id": 46})
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker") and world.writes == []


def requeued(world):
    """A decision that was used, with the assignment it made."""
    world.save()
    decision = world.decide()
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")
    return decision, next(iter(world.assignments.values()))


def test_a_change_after_the_requeue_is_not_carried_over(world):
    world.save()
    decision = world.decide()
    lose(world, "/requeue", committed=True)
    world.step(41, *decision)
    world.edit(41, priority=2)
    world.stages[41] = "assigned_waiting"
    row = world.step(41, *decision)
    assert said(row) == ("release_attempt", "pm") and row["retry_when"] == "Now" and world.writes == []
    # An assignment that can still begin is assessed by the PM.
    world.stages[41] = "start_ready"
    row = world.step(41, *decision)
    assert said(row) == ("refresh_assessment", "pm") and world.writes == []
    world.assess(41)
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker") and world.kinds() == ["routing-preview"]


def test_an_assignment_that_waits_names_what_it_waits_for(world):
    decision, assignment = requeued(world)
    world.stages[41] = "assigned_waiting"
    later = (utc_now() + timedelta(days=1)).isoformat()
    assignment["not_before"] = later
    row = world.step(41, *decision)
    assert said(row) == ("wait_start", "worker") and row["retry_at"] == later
    assignment["not_before"] = None
    world.tasks[41].update(dependencies=[3], agent_readiness={"start_ready": False, "blocker_codes": ["dependencies"]})
    row = world.step(41, *decision)
    assert said(row) == ("wait_prerequisite", "pm") and "task 3" in row["blocker"] and row["retry_at"] is None
    world.tasks[41].update(dependencies=[], agent_readiness={"start_ready": False, "blocker_codes": []})
    known = dict(world.capacity[WORKER])
    world.capacity[WORKER].update(observation={"state": "exhausted", "expires_at": "2099-01-05T00:00:00Z"})
    row = world.step(41, *decision)
    assert row["next_owner"] == {"role": "worker", "actor_id": WORKER} and row["retry_at"] == "2099-01-05T00:00:00Z"
    world.capacity[WORKER] = known
    row = world.step(41, *decision)
    assert said(row) == ("read_work_decision", "worker") and row["retry_at"] is None and row["retry_when"] != "Now"


def test_an_unreadable_history_is_read_again_in_the_next_pass(world):
    decision, _ = requeued(world)
    world.hooks.append(lambda request, path: httpx.Response(503, json={}) if path.endswith("/timeline/page") else None)
    row = world.step(41, *decision)
    assert said(row) == ("retry_readback", "coordinator") and "What became of the decision" in row["blocker"] and world.writes == []
    world.hooks.clear()
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")


def test_only_the_named_assessment_is_carried(world):
    world.save()
    decision = world.decide()
    lose(world, "/requeue", committed=True)
    world.step(41, *decision)
    named = world.assessments[41][0]
    world.assessments[41].insert(0, {**named, "id": 1, "task_version": 3, "required_skill_levels": {"python": 1}})
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker")
    assert world.assessments[41][0]["task_version"] == 6 and world.assessments[41][0]["required_skill_levels"] == named["required_skill_levels"]


def test_what_became_of_a_used_decision(world):
    decision, assignment = requeued(world)
    changed = world.file("changed", {**load_json(decision[1]), "reason": "Finish the saved work, please"})
    row = world.step(41, *changed)
    assert said(row) == ("begin_attempt", "worker") and row["decision"] == "changed" and world.writes == []
    world.events[41] += [{"item_type": "task_event", "title": "agent.progress", "payload": {}, "actor_type": "agent", "actor_id": WORKER,
                          "event_key": f"later-{number}"} for number in range(130)]
    assert said(world.step(41, *decision)) == ("begin_attempt", "worker") and world.writes == []
    assignment["state"] = "accepted"
    row = world.step(41, *decision)
    assert said(row) == ("continue_newer_attempt", "worker") and row["preview"] != "missing"
    assignment["state"] = "fulfilled"
    world.tasks[41].update(status="resolved", displayed_state="resolved")
    assert said(world.step(41, *decision)) == ("review", "reviewer")
    world.tasks[41].update(status="closed", displayed_state="closed", is_accepted=True)
    code, _, rows = world.run(*decision)
    assert code == 0 and said(rows[41]) == (None, None) and rows[41]["assignment_id"] == assignment["id"]
    # Returned by the reviewer: the rework has its own assignment.
    world.tasks[41].update(status="active", displayed_state="active", is_accepted=False)
    row = world.step(41, *decision)
    assert said(row) == ("drop_decision", "pm") and "active" in row["blocker"] and world.writes == []
    assert 41 not in world.run()[2]


def test_a_worker_that_began_before_the_preview_is_named(world):
    world.save()
    decision = world.decide()
    lose(world, "/requeue", committed=True)
    world.step(41, *decision)
    next(iter(world.assignments.values()))["state"] = "accepted"
    row = world.step(41, *decision)
    assert said(row) == ("continue_newer_attempt", "worker") and row["preview"] == "missing" and world.writes == []


def test_the_state_in_the_list_comes_before_a_used_decision(world):
    decision, _ = requeued(world)
    world.list_entry(41, ["live_verification_assignment_present", "resolved_execution_inconsistent"])
    assert said(world.step(41, *decision)) == ("finish_verification", "pm")
    # The unstarted assignment was released, so the saved work waits again.
    world.tasks[41].update(retained_work=world.kept)
    world.edit(41)
    world.actor(WORKER)["queued_assignments"] = 0
    world.list_entry(41)
    assert said(world.step(41, *decision)) == ("refresh_assessment", "pm")
    world.assess(41)
    row = world.step(41, *decision)
    assert said(row) == ("authorize_recovery", "pm") and "task_version" in row["blocker"] and world.writes == []


def test_a_requeue_by_hand_is_not_prepared_by_an_old_decision(world):
    world.save()
    world.add_worker(18)
    decision = world.decide()
    task = world.tasks[41]
    world.requeue(task, {"actor_id": 18, "expected_task_version": 5, "expected_live_assignment_ids": [], "expected_running_run_ids": [],
                         "expected_claim_generation": 1, "reason": "Start again"})
    row = world.step(41, *decision)
    assert said(row) == ("refresh_assessment", "pm") and row["decision"] == "changed" and world.writes == []
    world.assess(41)
    row = world.step(41, *decision)
    assert said(row) == ("begin_attempt", "worker") and row["preview"] == "missing" and world.writes == []


@pytest.mark.parametrize("status,change", [("postponed", {}), ("active", {"canceled_at": "2026-01-01T00:00:00Z"})])
def test_a_decision_for_work_that_waits_no_longer_is_dropped(world, status, change):
    world.save()
    decision = world.decide()
    del world.entries[41]
    world.edit(41, status=status, displayed_state="canceled" if change else status, **change)
    row = world.step(41, *decision)
    assert said(row) == ("drop_decision", "pm") and ("canceled" if change else status) in row["blocker"]
    assert 41 not in world.run()[2]


# -- several tasks -----------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("worker,taken", [(WORKER, False), (18, True)])
@pytest.mark.parametrize("numbers", [(41, 42, 43), (43, 41, 42)], ids=["hold last", "hold first"])
def test_one_hold_stops_no_other_task(world, numbers, worker, taken):
    # A delivery and a release that wait for their next decision.
    world.host.task_journal()
    world.host.run("--plan", world.fleet.plan, *world.host.decision("cut"))
    world.add_worker(18)
    for number in numbers:
        world.save(number)
    world.tasks[42]["routing_check"]["assignee_profile_id"] = worker + 10
    world.tasks[43]["blocked_reason"] = "Waiting"
    waiting, world.entries = world.entries, {}
    _, alone, _ = world.run()
    world.entries = waiting
    assert alone["deliveries"] and alone["releases"] and alone["retained"] == []
    decisions = (*world.decide(41), *world.decide(42, name="second"))
    _, result, rows = world.run(*decisions)
    assert said(rows[43]) == ("resolve_task_blockers", "pm") and said(rows[41]) == ("begin_attempt", "worker")
    assert said(rows[42]) == (("begin_attempt", "worker") if taken else ("finish_current_work", "worker"))
    assert len(world.assignments) == (2 if taken else 1)
    assert result["deliveries"] == alone["deliveries"] and result["releases"] == alone["releases"]


def seal_of(world, number):
    return world.runs[1000 + number]["execution_provenance"]["interruption_checkpoint"]


# One hold of each kind, on a task that has a worker of its own.
HOLDS = {
    "draft": lambda w, n: (w.save(n, worker=18), w.tasks[n]["retained_work"].update(kind="draft")),
    "old estimate": lambda w, n: w.save(n, worker=18, estimate_state="review_required"),
    "long commit": lambda w, n: w.save(n, worker=18, commit="a" * 64),
    "missing commit": lambda w, n: w.save(n, worker=18, commit="a" * 40),
    "other seal": lambda w, n: w.save(n, worker=18, seal=[f"https://github.com/example/project/commit/{'b' * 40}"]),
    "changes": lambda w, n: (w.save(n, worker=18), (w.tree / "left.txt").write_text("left")),
    "newer commit": lambda w, n: (w.save(n, worker=18), commit(w.tree, "later.txt")),
    "on the target": lambda w, n: w.save(n, worker=18, commit=git(w.root, "rev-parse", "origin/main")),
    "closed pull request": lambda w, n: w.pull(n, f"work-{n}", w.save(n, worker=18), state="CLOSED", link=n),
    "merged pull request": lambda w, n: w.pull(n, f"work-{n}", w.save(n, worker=18), state="MERGED", link=n),
    "blocked": lambda w, n: (w.save(n, worker=18), w.tasks[n].update(blocked_reason="Waiting")),
    "prerequisite": lambda w, n: (w.save(n, worker=18), w.edges.update({n: [
        {"kind": "task", "target_id": 1, "ready": False, "reason": "provider_merge_not_confirmed", "hold": None}]})),
    "other run": lambda w, n: (w.save(n, worker=18), seal_of(w, n).update(claim_generation=2)),
    "approval": lambda w, n: (w.save(n, worker=18), w.tasks[n].update(waiting_on=["owner"])),
    "assessment": lambda w, n: (w.save(n, worker=18), w.edit(n)),
    "reviewer": lambda w, n: (w.save(n, worker=18), w.tasks[n].update(feasibility_codes=["required_skill_missing"])),
    "start date": lambda w, n: (w.save(n, worker=18), w.tasks[n].update(min_start_date="2099-01-01")),
    "quota": lambda w, n: (w.save(n, worker=18), w.capacity[18].update(observation={"state": "paused", "expires_at": "2099-01-02T00:00:00Z"})),
    "verification": lambda w, n: (w.save(n, worker=18), w.list_entry(n, ["live_verification_assignment_present"])),
    "not released": lambda w, n: (w.save(n, worker=18), w.list_entry(n, ["claim_missing_expired_or_unauthorized"])),
    "not sealed": lambda w, n: (w.save(n, worker=18), w.list_entry(n, ["active_execution_inconsistent", "pending_recovery_signal"])),
    "unknown code": lambda w, n: (w.save(n, worker=18), w.list_entry(n, ["a_new_code"])),
}


@pytest.mark.parametrize("hold", HOLDS)
def test_each_hold_leaves_the_other_task_alone(world, hold):
    world.add_worker(18)
    world.save(41)
    # The held task is listed before the decided one, then after it.
    HOLDS[hold](world, 43)
    first = world.entries.pop(41)
    world.entries[41] = first
    row = world.step(43)
    assert row["next_action"] not in (None, "authorize_recovery", "begin_attempt")
    decision = world.decide(41)
    lose(world, "/requeue", committed=False)
    _, _, rows = world.run(*decision)
    assert said(rows[41]) == ("retry_readback", "coordinator") and rows[43] == row
    world.entries[43] = world.entries.pop(43)
    _, _, rows = world.run(*decision)
    assert said(rows[41]) == ("begin_attempt", "worker") and rows[43] == row and len(world.assignments) == 1


async def test_planned_work_goes_on_when_the_team_is_free():
    """The coordinator that gives out planned work leaves saved work alone and waits for the resumed attempt."""
    scope, views, _, dispatched, respond = workspace()
    planned = views["/tasks/31"]
    saved = dict(planned, id=41, status="active", priority=0, retained_work={"run_id": 7})
    views["/iterations/9/tasks"] = [saved, planned]
    worker = views["/agent/actors"][1]
    worker["queued_assignments"] = 1
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^finish_current_work$"):
            await tick(writer)
        assert dispatched == []
        worker["queued_assignments"] = 0
        assert (await tick(writer))["task"] == 31
    assert [command["task_id"] for command in dispatched] == [31]


def test_a_live_claim_names_the_end_of_its_lease(world):
    world.host.task_journal(stage="prepared")
    world.fleet.run_state("running")
    world.fleet.world.server.tasks[1].update(status="active", displayed_state="active", is_accepted=False, external_links=[],
                                             claim_expires_at="2099-01-01T18:00:00Z")
    _, result, _ = world.run()
    entry, = result["deliveries"]
    assert said(entry) == ("requeue_for_new_attempt", "pm") and entry["retry_at"] == "2099-01-01T18:00:00Z"
