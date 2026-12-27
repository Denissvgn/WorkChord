"""What becomes of a quota report whose request or answer was lost, on the real quota service.

After each test ``check_books`` compares the ledger, the journal and the
requests: see ``tests/support/quota_world.py``.
"""

from datetime import timedelta

import pytest
from sqlalchemy import event

from app.models.supplier_quota import SupplierQuotaLedgerEntry
from tests.support.quota_world import DAY, HOUR, MINUTE, NO_ANSWER, START, STEP, TEN, WEEK, World, clock_time
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_quota_observation import clock  # noqa: F401
from tests.test_supplier_capacity import clock as supplier_clock, run_clock  # noqa: F401
from tests.test_supplier_quota import _store

RECONCILED = "Measurement reconciled. Refresh the work decision"
KEPT = "WorkChord kept the reading only for the record"
UNCONFIRMED = "Unconfirmed actor measurement. Reconcile the supplier ledger"
FIRST_LOOK = "Unconfirmed actor measurement. WorkChord has no entry of the report from "
NEWER, ENDED = "newer_reading_recorded", "window_ended"
FAR = START + 6 * DAY
# The time from the loss to the next run. The window ends between them where a case says so.
WAITS = {"30 minutes": 30 * MINUTE, "1 day": DAY, "8 days": 8 * DAY, "30 days": 30 * DAY}


@pytest.fixture
async def world(delivery_store, clock, tmp_path, monkeypatch):  # noqa: F811
    factory, scenario, _ = delivery_store

    def stamp(_mapper, _connection, entry):
        # The default of the column is compiled once for all tests, so another clock cannot take its place.
        entry.created_at = clock.now()

    event.listen(SupplierQuotaLedgerEntry, "before_insert", stamp)
    await _store(factory, scenario)
    made = World(factory, scenario, clock, tmp_path, monkeypatch)
    try:
        yield made
        await made.check_books()
    finally:
        event.remove(SupplierQuotaLedgerEntry, "before_insert", stamp)
        for child in made.children:
            child.close()


def used(result, window="weekly"):
    assert isinstance(result, dict), result
    return float(result["windows"][window]["used"])


def set_aside(world, runs, report, reasons, first):
    """Two runs: the first look, and the look that sets the report aside. The record is complete."""
    looked, moved = runs
    assert looked.startswith(FIRST_LOOK + report["observed_at"]) and ", ".join(reasons) in looked
    assert (first + 10 * MINUTE).isoformat() in looked
    assert moved.startswith(f"The report from {report['observed_at']} is set aside")
    record = {"report": report, "reasons": reasons, "missing_since": first.isoformat(),
              "set_aside_at": (first + STEP).isoformat()}
    journal = world.journal()
    assert set(journal) == {"binding", "set_aside"}
    assert journal["set_aside"][-1] == record


async def next_runs(world, case, *, peer=False, ends=False, how, count):
    """The loss at ten and the runs after it, with the reading of a peer five minutes before the first."""
    wait = WAITS[case]
    await world.open(TEN + 20 * MINUTE if ends else FAR)
    report = await world.lose(how)
    first = TEN + wait
    if peer:
        reset = world.reset + ((first - world.reset) // WEEK + 1) * WEEK if ends else world.reset
        await world.report(world.peer, 2 if ends else 55, first - 5 * MINUTE, reset=reset)
        world.used = 55
    return report, first, await world.runs(first, count)


LOST_REQUESTS = [("30 minutes", True, False), ("1 day", True, False),
                 *((case, False, True) for case in WAITS), *((case, True, True) for case in WAITS)]


@pytest.mark.parametrize(("case", "peer", "ends"), LOST_REQUESTS)
async def test_a_lost_request_ends_in_a_fresh_reading(world, case, peer, ends):
    report, first, runs = await next_runs(world, case, peer=peer, ends=ends, how="request", count=3)
    journal = world.journal()
    # The third run overwrote the journal of the second. Its record is unchanged in it.
    assert journal["set_aside"] == [{
        "report": report, "reasons": [reason for reason, holds in ((NEWER, peer), (ENDED, ends)) if holds],
        "missing_since": first.isoformat(), "set_aside_at": (first + STEP).isoformat()}]
    assert runs[0].startswith(FIRST_LOOK) and "is set aside" in runs[1]
    assert used(runs[2]) == (3 if ends else 55)
    assert await world.entries(report) == []
    # In the open window the peer has recorded what the provider still shows.
    assert [sent["observed_at"] for sent in world.sent[1:]] == [(first + 2 * STEP).isoformat()] * ends


@pytest.mark.parametrize("figure", [50, 0])
@pytest.mark.parametrize("case", WAITS)
async def test_the_unchanged_figure_of_a_new_window_is_reported_once(world, case, figure):
    """50 is the figure of the lost report, 0 is what WorkChord assumes after a reset that nobody has read."""
    report, first, runs = await next_runs(world, case, ends=True, how="request", count=2)
    set_aside(world, runs, report, [ENDED], first)
    assert (await world.capacity())["observation"]["state"] == "reset"
    third = first + 2 * STEP
    world.reset, world.used = world.reset + ((third - world.reset) // WEEK + 1) * WEEK, figure
    assert used(await world.run(third)) == figure
    assert (await world.capacity())["observation"]["state"] == "current"
    assert used(await world.run(third + STEP)) == figure
    assert [sent["observed_at"] for sent in world.sent] == [report["observed_at"], third.isoformat()]


async def test_the_journal_between_the_looks_and_the_fresh_reading(world):
    await world.open(FAR)
    report = await world.lose("request")
    await world.report(world.peer, 55, TEN + 5 * MINUTE)
    before = world.journal()
    looked = await world.run(TEN + 30 * MINUTE)
    assert world.journal() == {**before, "missing": {"since": (TEN + 30 * MINUTE).isoformat(), "reasons": [NEWER]}}
    set_aside(world, [looked, await world.run(TEN + 30 * MINUTE + STEP)], report, [NEWER], TEN + 30 * MINUTE)


@pytest.mark.parametrize(("case", "peer", "ends"), [
    *((case, peer, ends) for case in ("30 minutes", "1 day") for peer in (False, True) for ends in (False, True)),
    *((case, peer, True) for case in ("8 days", "30 days") for peer in (False, True))])
async def test_a_lost_answer_is_reconciled_at_once(world, case, peer, ends):
    report, first, (reconciled,) = await next_runs(world, case, peer=peer, ends=ends, how="reply", count=1)
    assert reconciled == RECONCILED and set(world.journal()) == {"binding"} and world.sent == [report]
    assert world.ledger_reads == ["limit=100"]
    assert used(await world.run(first + STEP)) == (3 if ends else 55 if peer else 50)
    assert await world.entries(report) == [("weekly", "counted")]
    assert not {"missing", "set_aside"} & set(world.journal())


@pytest.mark.parametrize("case", ["30 minutes", "1 day"])
async def test_a_report_that_can_still_count_is_sent_again(world, case):
    world.sent_again = 1
    report, first, (reconciled,) = await next_runs(world, case, how="request", count=1)
    assert reconciled == RECONCILED and set(world.journal()) == {"binding"} and world.ledger_reads == ["limit=100"]
    assert used(await world.run(first + STEP)) == 50
    assert world.sent[:2] == [report, report] and await world.entries(report) == [("weekly", "counted")]
    # A day later the recorded reading is stale, so that the second run sends a fresh one.
    assert [sent["observed_at"] for sent in world.sent[2:]] == [(TEN + DAY + STEP).isoformat()] * (case == "1 day")


@pytest.mark.parametrize("recorded", [40, None])
async def test_the_window_of_the_report_ends_before_the_recorded_one(world, recorded):
    """The recorded window runs on, or none was ever recorded."""
    await world.open(FAR, recorded=recorded)
    world.reset = clock_time(18)
    report = await world.lose("request")
    runs = await world.runs(clock_time(19), 2)
    set_aside(world, runs, report, [ENDED], clock_time(19))
    assert used(await world.run(clock_time(19) + 2 * STEP)) == 3


async def test_only_the_recorded_window_ends(world):
    await world.open(clock_time(11))
    world.reset = FAR
    report = await world.lose("request")
    set_aside(world, await world.runs(clock_time(12), 2), report, [ENDED], clock_time(12))
    assert used(await world.run(clock_time(12) + 2 * STEP)) == 50


async def test_another_window_applies_since(world):
    await world.open(FAR, capture=True)
    report = await world.lose("request")
    await world.add_window("weekly-model")
    set_aside(world, await world.runs(clock_time(11), 2), report, ["windows_changed"], clock_time(11))
    world.event(clock_time(12), 55, windows=("weekly", "weekly-model"))
    result = await world.run(clock_time(12))
    assert (used(result), used(result, "weekly-model")) == (55, 55)


async def test_other_figures_with_the_same_time_are_another_report(world):
    await world.open(FAR)
    report = await world.lose("request")
    await world.report(world.actor, 51, TEN)
    set_aside(world, await world.runs(clock_time(11), 2), report, [NEWER], clock_time(11))
    other = {**report, "windows": [{**report["windows"][0], "used_percent": 51}]}
    assert await world.entries(report) == [] and await world.entries(other) == [("weekly", "counted")]
    world.used = 51
    assert used(await world.run(clock_time(12))) == 51


async def test_no_time_alone_releases_work_with_a_capture_file(world):
    """The file still holds the event of the report that was set aside. Only new events count."""
    await world.open(TEN + 10 * MINUTE, capture=True)
    report = await world.lose("request")
    first = TEN + 12 * MINUTE
    set_aside(world, await world.runs(first, 2), report, [ENDED], first)
    for later in (2 * STEP, HOUR):
        assert await world.run(first + later) == "Stale or future observation"
    world.event(clock_time(12), 3, reset=world.reset + WEEK)
    assert used(await world.run(clock_time(12))) == 3
    assert [sent["observed_at"] for sent in world.sent] == [TEN.isoformat(), clock_time(12).isoformat()]


# ---------------------------------------------------------------------- how far the ledger is read
@pytest.mark.parametrize("ends", [False, True])
@pytest.mark.parametrize("how", ["request", "reply"])
async def test_more_than_a_hundred_later_entries(world, how, ends):
    await world.open(START + 2 * DAY if ends else FAR)
    report = await world.lose(how)
    for number in range(130):
        await world.report(world.peer, 51 + number // 10, clock_time(11) + number * 10 * MINUTE)
    world.used = 64
    first = START + (3 * DAY if ends else DAY)
    looked = await world.run(first)
    page = await world._page("limit=100")
    assert world.ledger_reads[:2] == ["limit=100", f"limit=200&before_id={page['next_before_id']}"]
    assert len(world.ledger_reads) == 3
    if how == "reply":
        assert looked == RECONCILED and await world.entries(report) == [("weekly", "counted")]
    else:
        set_aside(world, [looked, await world.run(first + STEP)], report, [ENDED if ends else NEWER], first)
    assert used(await world.run(first + 2 * STEP)) == (3 if ends else 64)


async def test_no_page_is_read_that_cannot_hold_the_report(world):
    await world.open(FAR)
    for number in range(1, 231):
        await world.report(world.peer, 41 + number // 40, START + number * 10 * MINUTE)
    at = START + 2 * DAY
    report = await world.lose("request", at)
    await world.report(world.peer, 51, at + 5 * MINUTE)
    looked = await world.run(at + HOUR)
    assert looked.startswith(FIRST_LOOK) and world.ledger_reads == ["limit=100"]
    assert await world.entries(report) == []


@pytest.mark.parametrize("later", [1, 100])
async def test_an_entry_made_before_the_time_of_its_report_is_found(world, later):
    """The host's clock is four minutes ahead of the server's. With 100 later entries the report is on page two."""
    await world.open(FAR)
    world.losing = "reply"

    async def behind():
        world.clock.set(TEN)

    world.before_post = behind
    world.used = 50
    assert await world.run(TEN + 4 * MINUTE) == NO_ANSWER
    world.losing = world.before_post = None
    report = world.journal()["pending"]
    for number in range(later):
        await world.report(world.peer, 55, TEN + 4 * MINUTE + timedelta(milliseconds=number + 1),
                           handled=TEN + MINUTE)
    assert report["observed_at"] == (TEN + 4 * MINUTE).isoformat()
    assert await world.run(clock_time(11)) == RECONCILED
    assert await world.entries(report) == [("weekly", "counted")]
    assert len(world.ledger_reads) == (1 if later == 1 else 2)


async def test_a_page_is_compared_whole_when_the_server_clock_was_set_back(world):
    """By the server's clock the newest entry was made long before the report. The report is right behind it."""
    await world.open(FAR)
    report = await world.lose("reply")
    await world.report(world.peer, 45, START + 4 * MINUTE, handled=START + 5 * MINUTE)
    assert await world.run(clock_time(11)) == RECONCILED and world.ledger_reads == ["limit=100"]
    assert await world.entries(report) == [("weekly", "counted")]


# ---------------------------------------------------------------------- session limits, accounts and windows
@pytest.mark.parametrize("peer", [False, True])
@pytest.mark.parametrize("how", ["request", "reply"])
async def test_a_session_limit_in_the_lost_report(world, how, peer):
    await world.open(FAR)
    world.stop = clock_time(14)
    report = await world.lose(how)
    assert report["session_limited_until"] == clock_time(14).isoformat()
    if peer:
        await world.report(world.peer, 55, TEN + 5 * MINUTE)
        world.used = 55
    runs = await world.runs(clock_time(11), 4)
    paused = f"Session paused until {clock_time(14).isoformat()}"
    if how == "reply" or not peer:
        world.sent_again = int(how == "request")
        assert runs == [RECONCILED, *[paused] * 3]
    else:
        assert runs[0].startswith(FIRST_LOOK) and "is set aside" in runs[1]
        assert runs[2] == f"Supplier limit reached. Recheck at {clock_time(14).isoformat()}"
        assert "paused until" in runs[3]
        assert world.journal()["set_aside"][0]["report"] == report
        assert world.sent[-1]["session_limited_until"] == clock_time(14).isoformat()
    assert (await world.resolved())["session_limited_until"] is not None
    assert used(await world.run(clock_time(14, 1))) == (55 if peer else 50)


@pytest.mark.parametrize("ends", [False, True])
async def test_a_newer_session_limit_is_not_shortened(world, ends):
    await world.open(clock_time(14) if ends else FAR)
    report = await world.lose("request")
    world.stop = clock_time(15)
    world.clock.set(clock_time(11))
    await world.record(world.actor, {"harness": "codex", "observed_at": clock_time(11).isoformat(), "windows": [],
                                     "session_limited_until": world.stop.isoformat()})
    assert await world.run(clock_time(12)) == UNCONFIRMED
    assert world.sent == [report] and set(world.journal()) == {"binding", "pending"}
    if ends:
        set_aside(world, await world.runs(clock_time(14, 1), 2), report, [ENDED], clock_time(14, 1))
        assert "Session paused until" in await world.run(clock_time(14, 23))
        assert used(await world.run(clock_time(15, 1))) == 3
    else:
        assert (await world.resolved())["session_limited_until"] is not None
        world.sent_again = 1
        assert await world.run(clock_time(15, 1)) == RECONCILED
        assert world.sent == [report, report] and await world.entries(report) == [("weekly", "counted")]


async def test_a_confirmed_report_waits_for_the_end_of_a_session_limit_that_was_cleared(world):
    await world.open(FAR)
    world.stop = clock_time(14)
    report = await world.lose("reply")
    other = await world.new_account("Other")
    await world.link(TEN + 10 * MINUTE, other)
    await world.link(TEN + 20 * MINUTE, world.account)
    before = world.state.read_bytes()
    assert await world.run(clock_time(11)) == "Unconfirmed session hold"
    assert world.state.read_bytes() == before
    assert await world.run(clock_time(14, 1)) == RECONCILED
    assert used(await world.run(clock_time(14, 12))) == 50
    assert await world.entries(report) == [("weekly", "counted")]


async def test_an_actor_that_moved_away_and_back(world):
    await world.open(FAR)
    report = await world.lose("request")
    other = await world.new_account("Other")
    await world.link(TEN + 10 * MINUTE, other)
    before = world.state.read_bytes()
    assert await world.run(TEN + 15 * MINUTE) == "Supplier binding unavailable"
    assert world.state.read_bytes() == before
    await world.link(TEN + 30 * MINUTE, world.account)
    world.sent_again = 1
    looked, moved = await world.run(clock_time(10, 35)), await world.run(clock_time(11))
    assert looked.startswith(FIRST_LOOK) and "is set aside" in moved
    assert world.journal()["set_aside"] == [{
        "report": report, "reasons": ["supplier_measurement_before_assignment"],
        "missing_since": clock_time(10, 35).isoformat(), "set_aside_at": clock_time(11).isoformat()}]
    assert used(await world.run(clock_time(11, 11))) == 50
    assert await world.entries(report) == await world.entries(report, other) == []


@pytest.mark.parametrize("how", ["request", "reply"])
async def test_a_report_of_two_windows_is_one_report(world, how):
    both = ("weekly", "weekly-model")
    await world.open(FAR, capture=True, windows=both)
    report = await world.lose(how, windows=both)
    await world.report(world.peer, 55, TEN + 5 * MINUTE)
    if how == "reply":
        assert await world.run(clock_time(11)) == RECONCILED
        assert await world.entries(report) == [("weekly", "counted"), ("weekly-model", "counted")]
    else:
        set_aside(world, await world.runs(clock_time(11), 2), report, [NEWER], clock_time(11))
        assert [window["key"] for window in world.journal()["set_aside"][0]["report"]["windows"]] == list(both)
        assert await world.entries(report) == []


async def test_two_journals_of_one_actor(world):
    await world.open(FAR)
    report = await world.lose("request")
    second = world.path / "second" / "journal.json"
    world.used = 55
    assert used(await world.run(TEN + 5 * MINUTE, state=second)) == 55
    set_aside(world, await world.runs(clock_time(11), 2), report, [NEWER], clock_time(11))
    assert used(await world.run(clock_time(12))) == 55
    assert "set_aside" not in world.journal(second) and await world.entries(report) == []
    assert await world.entries(world.sent[1]) == [("weekly", "counted")]


# ---------------------------------------------------------------------- the server finishes late, or refuses
async def test_a_request_that_is_finished_between_the_looks(world):
    await world.open(FAR)
    report = await world.lose("request")
    await world.report(world.peer, 55, TEN + MINUTE)
    assert (await world.run(TEN + 2 * MINUTE)).startswith(FIRST_LOOK)
    world.clock.set(TEN + 5 * MINUTE)
    await world.record(world.actor, report)
    assert (await world.run(TEN + 15 * MINUTE)).startswith(KEPT)
    assert set(world.journal()) == {"binding"} and await world.entries(report) == [("weekly", "superseded")]


LATE = {
    "after a peer's reading": [("weekly", "superseded")],
    "for an ended window": [("weekly", "counted")],
    "two windows, the peer reported one": [("weekly", "superseded"), ("weekly-model", "counted")],
    "only the recorded window ended": [("weekly", "counted")],
}


@pytest.mark.parametrize("case", LATE)
async def test_a_request_that_is_finished_after_its_report_was_set_aside(world, case):
    """It gets its one entry. The record keeps saying that there was none when the report was set aside."""
    world.late = True
    two = case.startswith("two")
    windows = ("weekly", "weekly-model") if two else ("weekly",)
    reset = {"for an ended window": clock_time(11), "only the recorded window ended": clock_time(11)}.get(case, FAR)
    await world.open(reset, capture=two, windows=windows)
    if case.startswith("only"):
        world.reset = FAR
    report = await world.lose("request", **({"windows": windows} if two else {}))
    if reset == FAR:
        await world.report(world.peer, 55, TEN + 5 * MINUTE)
    first = clock_time(12)
    set_aside(world, await world.runs(first, 2), report, [NEWER if reset == FAR else ENDED], first)
    record = world.journal()["set_aside"]
    world.clock.set(first + 15 * MINUTE)
    await world.record(world.actor, report)
    assert await world.entries(report) == LATE[case]
    recorded = {row["key"]: float(row["used"]) for row in (await world.capacity())["windows"]}
    if reset == FAR:
        assert recorded["weekly"] == 55
    # A later reading that is sent is the recorded one, also where the late report had counted.
    world.used = 60
    if two:
        world.event(first + 2 * STEP, 60, windows=windows)
    result = await world.run(first + 2 * STEP)
    expected = 3 if case == "for an ended window" else 60
    assert [used(result, window) for window in windows] == [expected] * len(windows)
    assert world.sent[-1]["observed_at"] == (first + 2 * STEP).isoformat()
    assert world.journal()["set_aside"] == record and await world.entries(report) == LATE[case]


async def test_a_report_kept_as_a_possible_session_window_is_not_set_aside(world):
    await world.open(FAR)
    world.reset = clock_time(15)

    async def overtake():
        await world.report(world.peer, 60, TEN - timedelta(seconds=1), reset=FAR, handled=TEN)

    world.before_post = overtake
    report = await world.lose("reply")
    world.before_post = None
    assert await world.entries(report) == [("weekly", "superseded")]
    assert (await world.run(clock_time(16))).startswith(f"{KEPT} (possible_session_window)")
    assert set(world.journal()) == {"binding"}


async def test_an_account_that_is_off_while_the_report_is_handled(world):
    """The answer records nothing, but the server learns of the session limit."""
    await world.open(clock_time(18))
    world.stop = clock_time(14)
    report = await world.lose("request")
    before = world.state.read_bytes()
    world.sent_again = 2
    record = world.record

    async def while_off(actor, payload):
        await world.turn("disabled")
        try:
            return await record(actor, payload)
        finally:
            await world.turn("active")

    world.record = while_off
    for hour in (11, 12):
        assert await world.run(clock_time(hour)) == "Measurement refused"
        assert world.state.read_bytes() == before
    world.record = record
    assert (await world.resolved())["session_limited_until"] is not None and await world.entries(report) == []
    set_aside(world, await world.runs(clock_time(18, 5), 2), report, [ENDED], clock_time(18, 5))
    assert used(await world.run(clock_time(18, 27))) == 3
