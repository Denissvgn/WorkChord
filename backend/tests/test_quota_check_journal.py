"""The journal of the quota check: its texts, its order of writes, other processes, and journals of earlier versions.

``fixtures/quota-check-before-set-aside.json`` holds what the check did before it
could set a report aside: exit code, output, requests and journal after each step
of the sequences below. To record it, run ``test_a_sequence_goes_on_as_before``
on that version with ``QUOTA_CHECK_RECORD`` naming an empty file.
"""

import asyncio
from copy import deepcopy
from datetime import timedelta
import json
import os
from pathlib import Path

import pytest

from app.cli import iteration_limits
from app.cli.iteration_ci import Hold
from app.schemas.supplier_quota import SupplierAccountMerge
from app.services.supplier_quota_service import SupplierQuotaService
from tests.support.quota_world import DAY, HOUR, MINUTE, STEP, TEN, WEEK, clock_time
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_iteration_limits import NOW, Server, snapshot
from tests.test_quota_lost_report import (  # noqa: F401
    ENDED,
    FAR,
    FIRST_LOOK,
    KEPT,
    NEWER,
    RECONCILED,
    UNCONFIRMED,
    world,
)
from tests.test_quota_observation import clock  # noqa: F401
from tests.test_supplier_capacity import clock as supplier_clock, run_clock  # noqa: F401

BUSY = "Publication journal is busy or unavailable; resume with the same journal"
PENDING = "Reconcile pending supplier measurement"
BEFORE = Path(__file__).parent / "fixtures" / "quota-check-before-set-aside.json"


# ---------------------------------------------------------------------- the check on a stand-in server
class Stand(Server):
    """The stand-in server with a ledger that is read newest first and holds a peer's readings."""

    def __init__(self, path):
        super().__init__(path)
        self.entries, self.reads, self.snap, self.used = [], 0, None, 50
        self.show(50)

    def show(self, used, **more):
        self.used, self.snap = used, snapshot(used, NOW + 4 * DAY, **more)

    def _enter(self, actor, payload):
        self.entries.insert(0, {"kind": "observation", "actor_id": actor, "account_id": 4, "window_key": "weekly",
                                "created_at": self.now.isoformat(),
                                "details": {**payload["windows"][0], "observed_at": payload["observed_at"]}})

    def record(self, payload):
        receipt = super().record(payload)
        self._enter(5, payload)
        return receipt

    def ledger(self):
        self.reads += 1
        return deepcopy(self.entries)

    def peer(self, used, at):
        """Another agent of the account reports."""
        self.now = at
        payload = {"observed_at": at.isoformat(), "windows": [
            {"key": "weekly", "used_percent": used, "resets_at": (NOW + 4 * DAY).isoformat()}]}
        self.data["windows"][0].update(used=str(used), remaining=str(98.25 - used), observed_at=at.isoformat())
        self._enter(6, payload)

    def run(self, at=None, *, change=None, **options):
        self.now = at or self.now
        gate = self.gate()
        if change:
            change(gate)
        try:
            return gate.check(**{"report": True, **options})
        except Hold as hold:
            return str(hold)
        except TimeoutError:
            return "no answer"

    def lose(self, at, used=50, *, answer_only=False):
        def lost(payload):
            if answer_only:
                self.record(payload)
            raise TimeoutError

        self.show(used)
        assert self.run(at, change=lambda gate: setattr(gate, "measure", lost)) == "no answer"
        return self.journal()["pending"]

    def journal(self):
        return json.loads(self.path.read_text())


@pytest.fixture
def stand(tmp_path):
    return Stand(tmp_path / "journal.json")


def overtaken(stand):
    """A request is lost, and a peer reports five minutes later."""
    report = stand.lose(NOW)
    stand.peer(55, NOW + 5 * MINUTE)
    stand.show(55)
    return report


FIRST = NOW + 30 * MINUTE


def test_the_wait_is_ten_minutes_from_the_first_look(stand):
    overtaken(stand)
    looked, before = stand.run(FIRST), stand.path.read_bytes()
    assert stand.run(FIRST + 10 * MINUTE - timedelta(seconds=1)) == looked
    assert stand.path.read_bytes() == before
    assert "is set aside" in stand.run(FIRST + 10 * MINUTE)


def test_the_two_texts_name_the_next_step(stand):
    report = overtaken(stand)
    looked, moved = stand.run(FIRST), stand.run(FIRST + STEP)
    assert looked.startswith("Unconfirmed actor measurement")
    for part in (report["observed_at"], f"({NEWER})", "--report", (FIRST + 10 * MINUTE).isoformat()):
        assert part in looked
    for part in (report["observed_at"], "WorkChord has no entry of it", f"({NEWER})",
                 "The journal keeps it", "Run the check with --report again for a new reading",
                 "a capture file needs a new status event first"):
        assert part in moved
    assert "lost" not in looked + moved


@pytest.mark.parametrize("ends", [False, True])
def test_without_report_a_pending_report_changes_nothing(stand, ends):
    if ends:
        stand.lose(NOW)
        first = NOW + 5 * DAY
    else:
        overtaken(stand)
        first = FIRST
    for number in range(2):
        before = stand.path.read_bytes()
        for at in (first, first + STEP):
            assert stand.run(at, report=False) == PENDING and stand.path.read_bytes() == before
        assert not stand.writes and stand.reads == number
        if not number:
            assert stand.run(first).startswith(FIRST_LOOK)
            assert "missing" in stand.journal()


FAILURES = ["page 1", "page 2", "capacity", "no ledger"]


@pytest.mark.parametrize("second_look", [False, True])
@pytest.mark.parametrize("failure", FAILURES)
def test_no_look_counts_that_could_not_be_finished(stand, failure, second_look):
    report = overtaken(stand)
    for number in range(150):
        stand.peer(55, NOW + 6 * MINUTE + number * timedelta(seconds=1))
    pages = {"limit=100": {"items": stand.entries[:100], "has_more": True, "next_before_id": 51},
             "limit=200&before_id=51": {"items": stand.entries[100:], "has_more": False}}
    text = "WorkChord read failed (503) at /supplier-accounts/4"

    def fail(*_):
        raise Hold(text)

    def page(query):
        return fail() if failure == "page 1" or query != "limit=100" else pages[query]

    def broken(gate):
        if failure == "capacity":
            gate.capacity = fail
        elif failure == "no ledger":
            gate.ledger = None
        else:
            gate.ledger = lambda: iteration_limits.read_ledger(page, gate.since)

    def sound(gate):
        gate.ledger = lambda: iteration_limits.read_ledger(pages.__getitem__, gate.since)

    if second_look:
        assert stand.run(FIRST, change=sound).startswith(FIRST_LOOK)
    first, before = FIRST + STEP * second_look, stand.path.read_bytes()
    assert stand.run(first, change=broken) == (UNCONFIRMED if failure == "no ledger" else text)
    assert stand.path.read_bytes() == before
    if not second_look:
        assert stand.run(first, change=sound).startswith(FIRST_LOOK)
    assert "is set aside" in stand.run(first + STEP, change=sound)
    assert stand.journal()["set_aside"][0]["report"] == report and not stand.writes


def test_later_journals_keep_every_record(stand):
    kept = []
    for number, at in enumerate((NOW, NOW + 5 * HOUR)):
        report = stand.lose(at, 50 + 2 * number)
        stand.peer(51 + 2 * number, at + 5 * MINUTE)
        stand.show(51 + 2 * number)
        first = at + 10 * MINUTE
        assert stand.run(first).startswith(FIRST_LOOK)
        assert stand.journal().get("set_aside", []) == kept
        assert "is set aside" in stand.run(first + STEP)
        kept.append({"report": report, "reasons": [NEWER], "missing_since": first.isoformat(),
                     "set_aside_at": (first + STEP).isoformat()})
        assert stand.journal()["set_aside"] == kept

    def after(result, *keys):
        journal = stand.journal()
        assert journal["set_aside"] == kept and set(keys) <= set(journal)
        return result

    stand.show(60)
    assert after(stand.run(NOW + 6 * HOUR), "observed_at")["windows"]["weekly"]["used"] == "60"
    assert after(stand.run(NOW + 7 * HOUR, boundary=True), "observed_at")["refresh_decision"]
    stand.lose(NOW + 8 * HOUR, 62, answer_only=True)
    after(None, "pending")
    assert after(stand.run(NOW + 9 * HOUR)) == RECONCILED
    stand.show(64)
    receipt = {"actor_id": 5, "quota_recorded": False, "reason": NEWER}
    assert after(stand.run(
        NOW + 10 * HOUR, change=lambda gate: setattr(gate, "measure", lambda _: receipt))).startswith(KEPT)
    stand.show(100)
    assert after(stand.run(NOW + 11 * HOUR), "wake_at").startswith("Supplier limit reached")
    assert after(stand.run(NOW + 12 * HOUR), "wake_at").startswith("Supplier paused until")


PENDING_WITH = {"harness": "codex", "observed_at": NOW.isoformat(), "windows": [
    {"key": "weekly", "used_percent": 50, "resets_at": (NOW + 4 * DAY).isoformat()}]}
OWNER = {"actor": 5, "account": 4, "harness": "codex", "instance": ""}
RECORD = {"report": PENDING_WITH, "reasons": [NEWER], "missing_since": NOW.isoformat(), "set_aside_at": NOW.isoformat()}
LOOK = {"since": NOW.isoformat(), "reasons": [NEWER]}
UNREADABLE = {
    "cut": ('{"binding": {"actor": 5', "Cannot read JSON input"),
    "a list": ("[]", "Expected a JSON object"),
    "an unknown key in pending": ({"pending": {**PENDING_WITH, "note": 1}}, "Invalid pending quota report"),
    "pending without a time": ({"pending": {k: v for k, v in PENDING_WITH.items() if k != "observed_at"}}, None),
    **{f"damaged record {number}": ({"pending": PENDING_WITH, **damage}, "Invalid record of a missing quota report")
       for number, damage in enumerate((
           {"missing": {}}, {"missing": []}, {"missing": None}, {"missing": {**LOOK, "since": "soon"}},
           {"missing": {**LOOK, "since": "2026-03-28T12:00:00"}}, {"missing": {**LOOK, "reasons": NEWER}},
           {"set_aside": "text"}, {"set_aside": {}}, {"set_aside": None}, {"set_aside": [{}]},
           {"set_aside": [{**RECORD, "set_aside_at": 5}]}, {"set_aside": [{**RECORD, "reasons": [1]}]}))},
}


@pytest.mark.parametrize("report", [True, False])
@pytest.mark.parametrize("name", UNREADABLE)
def test_an_unreadable_journal_holds_and_stays(stand, name, report):
    content, text = UNREADABLE[name]
    stand.path.write_text(content if isinstance(content, str) else json.dumps({"binding": OWNER, **content}))
    before = stand.path.read_bytes()
    if text is None:
        # The command turns this error into a hold; see the test of the command line.
        with pytest.raises(KeyError):
            stand.run(NOW + 5 * DAY, report=report)
    else:
        assert stand.run(NOW + 5 * DAY, report=report).startswith(text)
    assert stand.path.read_bytes() == before and not stand.writes and not stand.reads


def test_sound_records_do_not_hold(stand):
    stand.path.write_text(json.dumps({"binding": OWNER, "set_aside": [RECORD]}))
    assert stand.run(NOW + HOUR)["windows"]["weekly"]["used"] == "50"


@pytest.mark.parametrize("other", [{"actor": 6}, {"account": 5}, {"harness": "other"}, {"instance": "http://other"}])
def test_a_foreign_journal_holds_and_stays(stand, other):
    stand.path.write_text(json.dumps({"binding": {**OWNER, **other}, "pending": PENDING_WITH}))
    before = stand.path.read_bytes()
    for at in (NOW + 5 * DAY, NOW + 5 * DAY + STEP):
        assert stand.run(at) == "Different quota journal owner"
    assert stand.path.read_bytes() == before and not stand.writes and not stand.reads


# ---------------------------------------------------------------------- the command line and the real application
async def lose_by_command(world, how, at=TEN, figure=50, **event):  # noqa: F811
    world.event(at, figure, **event)
    world.losing = how
    first = await world.command(at, "--report")
    world.losing = None
    assert first.code == 2 and first.err.startswith("HOLD: I/O failed")
    world.lost.append(world.journal()["pending"])
    return world.lost[-1]


async def test_the_command_from_the_loss_to_the_fresh_reading(world):  # noqa: F811
    await world.open(FAR, capture=True)
    report = await lose_by_command(world, "request")
    await world.report(world.peer, 55, TEN + 5 * MINUTE)
    first = TEN + 30 * MINUTE
    before = world.state.read_bytes()
    held = await world.command(first)
    assert (held.code, held.err) == (2, f"HOLD: {PENDING}\n") and world.state.read_bytes() == before
    looked = await world.command(first, "--report")
    assert looked.code == 2 and looked.err.startswith(f"HOLD: {FIRST_LOOK}{report['observed_at']}")
    moved = await world.command(first + STEP, "--report")
    assert moved.code == 2 and "is set aside" in moved.err and not looked.out + moved.out
    world.event(first + 2 * STEP, 60)
    done = await world.command(first + 2 * STEP, "--report")
    assert (done.code, done.err) == (0, "")
    # The list is in the journal only.
    assert set(json.loads(done.out)) == {
        "binding", "comparison", "observed_at", "refresh_decision", "rollover", "wake_at", "windows"}
    assert [item["report"] for item in world.journal()["set_aside"]] == [report]


async def test_the_command_reads_a_second_page_of_the_ledger(world):  # noqa: F811
    await world.open(FAR, capture=True)
    await lose_by_command(world, "reply")
    for number in range(110):
        await world.report(world.peer, 55, TEN + (number + 1) * MINUTE)
    world.requests.clear()
    held = await world.command(clock_time(13), "--report")
    assert (held.code, held.err) == (2, f"HOLD: {RECONCILED}\n")
    reads = [path.partition("?")[2] for _, path, _ in world.requests if "/ledger" in path]
    page = await world._page("limit=100")
    assert reads == ["limit=100", f"limit=200&before_id={page['next_before_id']}"]


async def test_the_command_holds_when_the_ledger_cannot_be_read(world):  # noqa: F811
    await world.open(FAR, capture=True)
    await lose_by_command(world, "request")
    await world.report(world.peer, 55, TEN + 5 * MINUTE)
    before, world.failing = world.state.read_bytes(), "/ledger"
    held = await world.command(clock_time(11), "--report")
    assert held.code == 2 and held.err.startswith("HOLD: WorkChord read failed (503) at /supplier-accounts/")
    assert world.state.read_bytes() == before


async def test_a_report_that_the_server_refuses_is_tried_until_its_window_ends(world):  # noqa: F811
    await world.open(clock_time(18), capture=True)
    report = await lose_by_command(world, "request")
    before, world.refusing, world.sent_again = world.state.read_bytes(), 503, 2
    for number, hour in enumerate((11, 12), 2):
        held = await world.command(clock_time(hour), "--report")
        assert held.code == 2 and held.err.startswith("HOLD: I/O failed")
        assert world.state.read_bytes() == before and world.sent == [report] * number
    world.refusing = None
    assert FIRST_LOOK in (await world.command(clock_time(18, 5), "--report")).err
    moved = await world.command(clock_time(18, 16), "--report")
    assert f"is set aside: WorkChord has no entry of it ({ENDED})" in moved.err
    world.event(clock_time(18, 27), 3, reset=clock_time(18) + WEEK)
    assert (await world.command(clock_time(18, 27), "--report")).code == 0


@pytest.mark.parametrize("how", ["request", "reply"])
async def test_after_a_merge_new_files_go_on_and_the_old_journal_stays(world, how):  # noqa: F811
    await world.open(FAR, capture=True)
    report = await lose_by_command(world, how)
    before, kept = world.state.read_bytes(), await world.new_account("Kept")
    world.clock.set(TEN + 10 * MINUTE)
    async with world.factory() as db:
        await SupplierQuotaService(db).merge_accounts(kept, SupplierAccountMerge(source_account_id=world.account))
    at = clock_time(11)
    world.event(at, 52)
    old = await world.command(at, "--report")
    assert (old.code, old.err) == (2, "HOLD: A linked subscription with a known harness is required\n")
    foreign = await world.command(at, "--report", account=kept)
    assert (foreign.code, foreign.err) == (2, "HOLD: Different quota journal owner\n")
    assert world.state.read_bytes() == before and world.sent == [report]
    new = world.path / "new" / "journal.json"
    world.capture_file = world.path / "new" / "capture.json"
    world.capture_file.parent.mkdir()
    world.event(at, 52, account=kept)
    done = await world.command(at, "--report", account=kept, state=new)
    assert (done.code, done.err) == (0, "") and world.state.read_bytes() == before
    assert await world.entries(report) == ([] if how == "request" else [("weekly", "counted")])
    assert await world.entries(report, kept) == []


@pytest.mark.parametrize("name", ["cut", "pending without a time", "damaged record 0", "damaged record 6", "foreign"])
async def test_the_command_holds_on_a_journal_that_it_cannot_use(world, name):  # noqa: F811
    await world.open(FAR, capture=True)
    report = await lose_by_command(world, "reply")
    owner, sound = world.journal()["binding"], world.state.read_bytes()
    content, text = ({}, "Different quota journal owner") if name == "foreign" else UNREADABLE[name]
    if name == "foreign":
        owner["actor"] = world.peer
    if not isinstance(content, str):
        content = json.dumps({"binding": owner, "pending": report, **deepcopy(content)})
        content = content.replace('"harness": "codex"', f'"harness": "{world.harness}"')
    world.state.write_text(content)
    before = world.state.read_bytes()
    world.event(clock_time(11), 55)
    held = await world.command(clock_time(11), "--report")
    assert held.code == 2 and held.err.startswith(f"HOLD: {text or 'Invalid input or service response'}")
    assert "Traceback" not in held.err and world.state.read_bytes() == before and world.sent == [report]
    world.state.write_bytes(sound)


# ---------------------------------------------------------------------- processes that end, and two at once
async def _ends(world, at, end):  # noqa: F811
    child = world.child()
    assert await child.command(at, "--report", end=end) is None


@pytest.mark.parametrize("end", ["before the request", "after the server committed", "after the repeated request",
                                 "before the note", "after the note", "before the move", "after the move"])
async def test_a_process_that_ends_leaves_the_report_or_its_record(world, end):  # noqa: F811
    await world.open(FAR, capture=True)
    world.event(TEN, 50)
    recorded = end in ("after the server committed", "after the repeated request", "before the request")
    if end == "before the request":
        await _ends(world, TEN, ("after", 1))
    elif end == "after the server committed":
        await _ends(world, TEN, ("answer", 1))
    else:
        await lose_by_command(world, "request")
        if end == "after the repeated request":
            world.sent_again = 1
            await _ends(world, TEN + 10 * MINUTE, ("answer", 1))
    report = {"harness": world.harness, "observed_at": TEN.isoformat(), "windows": [
        {"key": "weekly", "used_percent": "50.000000", "resets_at": FAR.isoformat()}]}
    first = TEN + 30 * MINUTE
    if not recorded:
        await world.report(world.peer, 55, TEN + 5 * MINUTE)
        if end.endswith("the move"):
            assert (await world.command(first - STEP, "--report")).code == 2
            await _ends(world, first, (end.split()[0], 1))
        else:
            await _ends(world, first - STEP, (end.split()[0], 1))

    def left():
        journal = world.journal()
        listed = [item["report"] for item in journal.get("set_aside", [])]
        assert [journal[key] for key in ("pending",) if key in journal] + listed == [report]
        return listed

    assert bool(left()) == (end == "after the move")
    texts = []
    for number in range(4):
        at = first + number * STEP
        world.event(at, 60)
        done = await world.command(at, "--report")
        texts.append(done.err)
        if done.code == 0:
            break
        if not recorded:
            left()
    assert done.code == 0, texts
    assert await world.entries(report) == ([("weekly", "counted")] if recorded else [])
    assert [item["report"] for item in world.journal().get("set_aside", [])] == ([] if recorded else [report])


@pytest.mark.parametrize("moment", ["first look", "second look", "between request and answer"])
async def test_a_second_process_waits_for_the_first(world, moment):  # noqa: F811
    await world.open(FAR, capture=True)
    report, at = None, TEN
    if moment == "between request and answer":
        world.event(TEN, 50)
    else:
        report = await lose_by_command(world, "request")
        await world.report(world.peer, 55, TEN + 5 * MINUTE)
        at = clock_time(11)
        if moment == "second look":
            assert FIRST_LOOK in (await world.command(at, "--report")).err
            at += STEP
    seen = []

    async def during(method, path):
        if not seen and ("/ledger" in path if report else method == "POST"):
            before = world.state.read_bytes()
            second = await world.command(at, "--report")
            seen.append((second.code, second.err, world.state.read_bytes() == before))

    first = await world.child().command(at, "--report", during=during)
    assert seen == [(2, f"HOLD: {BUSY}\n", True)]
    if report is None:
        assert first.code == 0 and len(world.sent) == 1
    else:
        assert ("is set aside" if moment == "second look" else FIRST_LOOK) in first.err


async def test_two_processes_that_start_together_leave_the_report_or_one_record(world):  # noqa: F811
    await world.open(FAR, capture=True)
    report = await lose_by_command(world, "request")
    await world.report(world.peer, 55, TEN + 5 * MINUTE)
    assert FIRST_LOOK in (await world.command(clock_time(11), "--report")).err
    due, at, child = world.state.read_bytes(), clock_time(11) + STEP, world.child()
    # The process is up before the first pair.
    assert (await child.command(at)).err == f"HOLD: {PENDING}\n"
    world.event(at, 55)
    for _ in range(20):
        world.state.write_bytes(due)
        both = await asyncio.gather(child.command(at, "--report"), world.command(at, "--report"))
        if [done.err for done in both] == [f"HOLD: {BUSY}\n"] * 2:
            # Two processes that take the lock at the same moment can both be refused it. The next check goes on.
            assert world.state.read_bytes() == due
            both = [await world.command(at, "--report")]
        journal = world.journal()
        assert [item["report"] for item in journal["set_aside"]] == [report] and "pending" not in journal
        winner, = [done for done in both if "is set aside" in done.err]
        for other in both:
            # It held while the first one worked, or it came after it and took the fresh reading.
            assert other is winner or other.err == f"HOLD: {BUSY}\n" or (other.code, other.err) == (0, "")


# ---------------------------------------------------------------------- the same as before
async def _peer(world, used, at, **options):  # noqa: F811
    await world.report(world.peer, used, at, **options)


def _step(at, used=None, *options, before=None, losing=None, refusing=None, overtaken_by=None, **event):
    return dict(at=at, used=used, options=options, before=before, losing=losing, refusing=refusing,
                overtaken_by=overtaken_by, event=event)


R = "--report"
SEQUENCES = {
    "a check without report": [_step(TEN, 50)],
    "an unchanged figure": [_step(TEN, 40), _step(clock_time(11), 40, R)],
    "a changed figure": [_step(TEN, 50, R), _step(clock_time(11), 50), _step(clock_time(12), 52, R)],
    "a lower figure": [_step(TEN, 30, R, single=True), _step(clock_time(11), 30, R)],
    "a boundary": [_step(TEN, 40, R, "--boundary"), _step(clock_time(11), 45, R, "--boundary")],
    "a used-up week": [_step(TEN, 100, R), _step(clock_time(11), 100, R), _step(clock_time(12), 90, R, "--boundary"),
                       _step(clock_time(13), 90, R)],
    "a session limit": [_step(TEN, 50, R, stop=clock_time(14)), _step(clock_time(11), 50, R),
                        _step(clock_time(14, 1), 50, R)],
    "a possible session window": [_step(TEN, 10, R, reset=clock_time(15))],
    "a refused request": [_step(TEN, 50, R, refusing=422)],
    "a lost answer": [_step(TEN, 50, R, losing="reply"), _step(clock_time(11), 50), _step(clock_time(11), 50, R),
                      _step(clock_time(12), 55, R)],
    "a lost answer, 30 days later": [_step(TEN, 50, R, losing="reply"),
                                     _step(TEN + 30 * DAY, 3, R, reset=FAR + 4 * WEEK),
                                     _step(TEN + 30 * DAY + HOUR, 3, R, reset=FAR + 4 * WEEK)],
    "a lost answer and a peer": [_step(TEN, 50, R, losing="reply"), _step(
        clock_time(11), 55, R, before=lambda world: _peer(world, 55, TEN + 5 * MINUTE)), _step(clock_time(12), 55, R)],
    "a lost request": [_step(TEN, 50, R, losing="request"), _step(clock_time(11), 50, R), _step(clock_time(12), 50, R)],
    "overtaken": [_step(TEN, 50, R, overtaken_by=55), _step(clock_time(11), 55, R)],
    "overtaken, and the answer lost": [_step(TEN, 50, R, overtaken_by=55, losing="reply"), _step(clock_time(11), 55, R),
                                       _step(clock_time(12), 55, R)],
    "a lost answer with a session limit": [_step(TEN, 50, R, stop=clock_time(14), losing="reply"),
                                           _step(clock_time(11), 50, R), _step(clock_time(12), 50, R),
                                           _step(clock_time(14, 1), 55, R)],
    "a newer session limit": [_step(TEN, 50, R, losing="request"), _step(
        clock_time(12), 50, R, before=lambda world: _limited(world, clock_time(11), clock_time(15))),
        _step(clock_time(15, 1), 50, R), _step(clock_time(16), 55, R)],
}


async def _limited(world, at, stop):  # noqa: F811
    world.clock.set(at)
    await world.record(world.actor, {"harness": world.harness, "observed_at": at.isoformat(), "windows": [],
                                     "session_limited_until": stop.isoformat()})


async def _take(world, step):  # noqa: F811
    """One step of a sequence, and all that can be seen of it."""
    if step["before"]:
        await step["before"](world)
    world.event(step["at"], step["used"], **step["event"])
    world.losing, world.refusing, by = step["losing"], step["refusing"], step["overtaken_by"]
    if by:
        async def overtake():
            await _peer(world, by, step["at"] + timedelta(seconds=1), handled=step["at"])
        world.before_post = overtake
    world.requests.clear()
    done = await world.command(step["at"], *step["options"])
    world.losing = world.refusing = world.before_post = None
    return {"exit": done.code, "output": done.out, "error": done.err, "requests": deepcopy(world.requests),
            "journal": world.state.read_text() if world.state.exists() else None}


# The time of the next check after a loss, and what happened before it.
OPEN_ENDED = {
    "a peer's newer reading": (clock_time(11), lambda world: _peer(world, 55, TEN + 5 * MINUTE)),
    "the window ended": (FAR + HOUR, None),
    "30 days": (TEN + 30 * DAY, None),
    "the report's window ended first": (clock_time(19), None),
    "only the recorded window ended": (clock_time(12), None),
    "more than 100 later entries": (clock_time(13), lambda world: _many(world)),
    "other figures at the same time": (clock_time(11), lambda world: world.report(world.actor, 51, TEN)),
    "moved away and back": (clock_time(11), lambda world: _moved(world)),
    "another window applies": (clock_time(11), lambda world: world.add_window("weekly-model")),
}


async def _many(world):  # noqa: F811
    for number in range(110):
        await _peer(world, 55, TEN + (number + 1) * MINUTE)


async def _moved(world):  # noqa: F811
    await world.link(TEN + 10 * MINUTE, await world.new_account("Other"))
    await world.link(TEN + 30 * MINUTE, world.account)


async def _open_ended(world, name):  # noqa: F811
    """The loss and the first check after it."""
    recorded, own = {"the report's window ended first": (FAR, clock_time(18)),
                     "only the recorded window ended": (clock_time(11), FAR)}.get(name, (FAR, FAR))
    await world.open(recorded, capture=True)
    world.reset = own
    lost = await _take(world, _step(TEN, 50, R, losing="reply" if name.startswith("more") else "request"))
    at, before = OPEN_ENDED[name]
    if before:
        await before(world)
    return lost, at


def _recording() -> Path | None:
    return Path(os.environ["QUOTA_CHECK_RECORD"]) if "QUOTA_CHECK_RECORD" in os.environ else None


def _before(name, steps):
    """What the earlier version did. On that version the steps are written instead."""
    if target := _recording():
        known = json.loads(target.read_text() or "{}") if target.exists() else {}
        target.write_text(json.dumps({**known, name: steps}, indent=1, sort_keys=True) + "\n")
        return steps
    return json.loads(BEFORE.read_text())[name]


@pytest.fixture
def sqlite_only(delivery_store):  # noqa: F811
    """The recorded steps name the ids of one database. Both databases are covered by the tests above."""
    factory, _, _ = delivery_store
    if factory.kw["bind"].dialect.name != "sqlite":
        pytest.skip("The recorded steps are compared on SQLite")


@pytest.mark.parametrize("name", SEQUENCES)
async def test_a_sequence_goes_on_as_before(sqlite_only, world, name):  # noqa: F811
    """Each step starts from the journal that the earlier version left."""
    await world.open(FAR, capture=True)
    known, steps = None if _recording() else _before(name, None), []
    for number, step in enumerate(SEQUENCES[name]):
        if known and number and known[number - 1]["journal"]:
            world.state.write_text(known[number - 1]["journal"])
        steps.append(await _take(world, step))
        if known:
            assert steps[-1] == known[number]
    assert len(steps) == len(_before(name, steps))


@pytest.mark.parametrize("name", OPEN_ENDED)
async def test_a_journal_of_the_earlier_version_that_never_ended_goes_on(sqlite_only, world, name):  # noqa: F811
    lost, at = await _open_ended(world, name)
    title = f"no end: {name}"
    if _recording():
        # Three checks of the earlier version: all hold, and the report stays pending.
        checks = [await _take(world, _step(at + number * STEP, 60, R)) for number in range(3)]
        assert all(check["exit"] == 2 and "pending" in json.loads(check["journal"]) for check in checks)
        world.lost.clear()
        _before(title, [lost, *checks])
        return
    earlier = _before(title, None)
    assert lost == earlier[0]
    report = json.loads(earlier[-1]["journal"])["pending"]
    world.state.write_text(earlier[-1]["journal"])
    world.sent_again, world.lost = int(name.startswith("moved")), [report]
    recorded = name.startswith("more")
    first = await _take(world, _step(at, 60, R))
    if recorded:
        assert first["error"] == f"HOLD: {RECONCILED}\n"
    else:
        assert first["error"].startswith(f"HOLD: {FIRST_LOOK}")
        assert "is set aside" in (await _take(world, _step(at + STEP, 60, R)))["error"]
    while world.reset <= at + 2 * STEP:
        world.reset += WEEK
    windows = ("weekly", "weekly-model") if name.startswith("another") else ("weekly",)
    done = await _take(world, _step(at + 2 * STEP, 60, R, windows=windows))
    assert (done["exit"], done["error"]) == (0, "")
    assert [item["report"] for item in world.journal().get("set_aside", [])] == ([] if recorded else [report])


def test_the_recorded_steps_hold_no_key():
    text = BEFORE.read_text().lower()
    assert "api-key" not in text and "worker-key" not in text and "authorization" not in text


