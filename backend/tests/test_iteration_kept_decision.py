"""Which journal entry a row of the recovery list or of a used decision speaks for, against a stand-in WorkChord."""

from itertools import count
import json

import httpx
import pytest

from tests.support.saved_work import RUNTIME, SavedWorld, WORKER, said
from tests.test_iteration_delivery import fleet  # noqa: F401
from tests.test_iteration_release import REPO, commit


STEP = ("next_owner", "next_action", "blocker", "retry_at", "retry_when")
GOES_ON, DROP = ("continue_newer_attempt", "worker"), ("drop_decision", "pm")


def takes(entry, row):
    """Whether an entry says what the row says."""
    return {name: entry.get(name) for name in STEP} == {name: row[name] for name in STEP}


class Attempts:
    """The attempts of one task, one after the other, each with the journal that its `run` left on the host."""

    def __init__(self, world, task_id=1, worker=WORKER):
        self.world, self.task_id, self.worker = world, task_id, worker
        self.tree, head = world.branch(f"work-{task_id}")
        world.save(task_id, worker=worker, commit=head)
        self.assignment, self.run = 2000 + task_id, 1000 + task_id
        self.journal("first")

    @property
    def task(self):
        return self.world.tasks[self.task_id]

    def state(self, status, **facts):
        self.world.edit(self.task_id, status=status, displayed_state=status, **facts)

    def journal(self, name, stage="prepared", **changes):
        """The journal of the attempt of now. It stopped at its push, or its work was submitted."""
        self.world.host.task_journal(self.task_id, stage, f"{self.task_id}-{name}", **{
            "assignment_id": self.assignment, "run_id": self.run, "actor_id": self.worker, **changes})

    def resume(self, name):
        """A decision for the attempt that ended, and the pass that uses it."""
        decision = self.world.decide(self.task_id, name=f"{self.task_id}-{name}")
        assert said(self.world.step(self.task_id, *decision)) == ("begin_attempt", "worker")
        return decision

    def begin(self):
        row = max((row for row in self.world.assignments.values() if row["task_id"] == self.task_id), key=lambda row: row["id"])
        row["state"], self.assignment, self.run = "accepted", row["id"], row["id"] + 5000
        self.world.runs[self.run] = {
            "id": self.run, "task_id": self.task_id, "actor_id": self.worker, "assignment_id": row["id"], "claim_generation": 2,
            "status": "running", "tool_name": RUNTIME, "model": "m", "harness_sessions": [], "execution_provenance": {}}

    def submit(self, name):
        """The attempt of now has submitted its work."""
        self.world.assignments[self.assignment]["state"], self.world.runs[self.run]["status"] = "fulfilled", "succeeded"
        self.state("resolved")
        self.journal(name, "worker_fulfillment_verified")

    def lose(self):
        """The attempt of now is sealed, and nobody has released it."""
        self.world.list_entry(self.task_id, ["execution_interrupted"], running_run_ids=[self.run], claim_generation=2,
                              live_assignments=[{"id": self.assignment}])

    def release(self):
        """The PM releases the sealed attempt, estimates its commit and assesses the task."""
        world, head = self.world, commit(self.tree, f"more-{self.run}.txt")
        world.assignments[self.assignment]["state"] = "cancelled"
        world.runs[self.run].update(status="canceled", execution_provenance={"interruption_checkpoint": {
            "source": "sealed_worker_checkpoint", "output_state": "retained", "run_id": self.run, "actor_id": self.worker,
            "assignment_id": self.assignment, "claim_generation": 2, "commit_urls": [f"https://github.com/{REPO}/commit/{head}"]}})
        world.edit(self.task_id, retained_work={**world.kept, "run_id": self.run, "evidence_revision": head})
        world.actor(self.worker)["queued_assignments"] = 0
        world.assess(self.task_id)
        world.list_entry(self.task_id, claim_generation=2)


@pytest.fixture
def world(fleet):  # noqa: F811
    world = SavedWorld(fleet)
    # A later assignment has a later number than the ones that ended.
    world.numbers = count(3000)
    return world


@pytest.fixture
def task(world):
    return Attempts(world)


def entries(world, *decisions):
    """The entries of one pass by their journal, and the rows by their task."""
    _, result, rows = world.run(*decisions)
    return {entry["journal"].removesuffix(".json"): entry for entry in result["deliveries"]}, rows


def second_attempt(task):
    """The first attempt has ended, and its decision was used. The new attempt has begun."""
    decision = task.resume("one")
    task.begin()
    return decision


# -- the task goes back ----------------------------------------------------------------------------------


def test_a_task_that_was_reopened_keeps_the_steps_of_its_journals(world, task):
    decision = second_attempt(task)
    task.submit("second")
    task.state("active")
    alone, rows = entries(world)
    assert rows == {} and {name: said(entry) for name, entry in alone.items()} == dict.fromkeys(
        ("1-first", "1-second"), ("requeue_for_new_attempt", "pm"))
    kept, rows = entries(world, *decision)
    assert kept == alone and said(rows[1]) == DROP


def test_a_postponed_task_waits_for_the_pm(world, task):
    decision = second_attempt(task)
    task.state("postponed")
    alone, _ = entries(world)
    kept, rows = entries(world, *decision)
    assert kept == alone and said(kept["1-first"]) == ("hold", "pm") and "postponed" in kept["1-first"]["blocker"]
    assert said(rows[1]) == GOES_ON


def test_a_submission_whose_answer_was_lost_is_confirmed(world, task):
    """The journal does not know yet that WorkChord has the work."""
    decision = second_attempt(task)
    task.submit("second")
    task.journal("second")
    alone, _ = entries(world)
    kept, rows = entries(world, *decision)
    assert kept["1-second"] == alone["1-second"] and said(kept["1-second"]) == ("confirm_submit", "worker")
    assert said(rows[1]) == ("review", "reviewer") and takes(kept["1-first"], rows[1])


@pytest.mark.parametrize("listed", [True, False])
def test_a_journal_that_cannot_be_judged_stays_with_the_operator(world, task, listed):
    decision = second_attempt(task)
    task.journal("second")
    path = world.host.deliveries / "1-second.json"
    record = json.loads(path.read_text())
    del record["assignment_id"]
    path.write_text(json.dumps(record))
    if listed:
        task.lose()
    alone, _ = entries(world)
    kept, rows = entries(world, *decision)
    assert kept["1-second"] == alone["1-second"] and said(kept["1-second"]) == ("reconcile", "operator")
    assert takes(kept["1-first"], rows[1]) and said(rows[1]) == (("release_attempt", "pm") if listed else GOES_ON)


def test_an_unread_list_speaks_for_no_journal(world, task):
    decision = second_attempt(task)
    world.host.task_journal(2, "prepared", "foreign", repository="example/other")
    expected, _ = entries(world)
    world.hooks.append(lambda request, path: httpx.Response(503, json={}) if path == "/agent/recovery" else None)
    for extra in ((), decision):
        found, rows = entries(world, *extra)
        assert found == expected and list(rows) == [None] and said(rows[None]) == ("retry_readback", "coordinator")
        assert said(found["foreign"]) == ("reconcile", "operator")


# -- a third attempt, and a task beside it ------------------------------------------------------------------


def test_two_ended_attempts_and_a_third(world, task):
    world.add_worker(18)
    first = second_attempt(task)
    task.journal("second")
    # The second attempt is sealed, and its row speaks for each journal of the task.
    task.lose()
    found, rows = entries(world, *first)
    assert said(rows[1]) == ("release_attempt", "pm") and set(found) == {"1-first", "1-second"}
    assert all(takes(entry, rows[1]) for entry in found.values())
    task.release()
    found, rows = entries(world, *first)
    assert said(rows[1]) == ("authorize_recovery", "pm") and "differs in" in rows[1]["blocker"] and "run_id" in rows[1]["blocker"]
    assert all(takes(entry, rows[1]) for entry in found.values())
    ended = task.assignment
    second = task.resume("two")

    def the_first_is_used(*decisions):
        alone, none = entries(world)
        kept, rows = entries(world, *decisions)
        assert none == {} and kept == alone and said(rows[1]) == DROP and f"Assignment {ended} " in rows[1]["blocker"]
        carried = f"Assignment {max(world.assignments)} carries this task now"
        assert [(said(kept[name]), kept[name]["blocker"]) for name in ("1-first", "1-second")] == [(GOES_ON, carried)] * 2
        return kept

    assert set(the_first_is_used(*first, *second)) == {"1-first", "1-second"}
    task.begin()
    task.journal("third")
    for decisions in ((*first, *second), first):
        assert said(the_first_is_used(*decisions)["1-third"]) == ("requeue_for_new_attempt", "pm")

    def the_second_is_used(*decisions):
        alone, _ = entries(world)
        kept, rows = entries(world, *decisions)
        assert said(rows[1]) == GOES_ON and rows[1]["assignment_id"] == task.assignment and kept["1-third"] == alone["1-third"]
        assert all(takes(kept[name], rows[1]) for name in ("1-first", "1-second"))
        return kept, rows

    kept, rows = the_second_is_used(*second, *first)
    # Another task that waits beside it has a row and a journal of its own.
    Attempts(world, 2, worker=18)
    beside, all_rows = the_second_is_used(*second, *first)
    assert takes(beside.pop("2-first"), all_rows[2]) and said(all_rows[2]) == ("authorize_recovery", "pm")
    assert beside == kept and all_rows[1] == rows[1]
