"""The status line at the end of a window is not a new reading.

Claude Code leaves a window out of its status line input once the window has ended. The figures it then shows can
be from before the end, so such an event frees no agent and confirms no lower figure until the runtime has
answered again.
"""

from collections import Counter
from datetime import timedelta
from decimal import Decimal
import json
import random

import pytest

from app.schemas.supplier_quota import SupplierObservationCreate
from app.services.supplier_quota_service import SupplierQuotaService
from tests.support.quota_capture_child import ENDED, HELD, capturing
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_quota_observation import clock  # noqa: F401
from tests.test_quota_renewal import (
    AFTER_LIMIT, BUSY, CONFIRM, DUPLICATE, LIMIT, NEWER, OTHER_END, STALE_READING, WEEK_END,
    at, check, earlier_file, feed, observation, samples, status, team, usage_report, world,  # noqa: F401
)
from tests.test_supplier_capacity import clock as supplier_clock, run_clock  # noqa: F401

NO_WEEK = "Missing or invalid supplier percentage"
NO_BUCKET = "Missing subscription windows"
PASSED = "Stale or inconsistent provider reset time"
WAIT = "Waiting for a reading after the session limit"

# What WorkChord shows of the agent: its session limit still runs, or only the clock ended it, or a reading is current.
PAUSED = ("paused", "session_limited")
ON_HOLD = ("reset", "session_limited")
CURRENT = ("current", "newer_reading_unknown")

END = at(11)  # The five-hour window of the limit ends.
LATER = at(15)


def claude(weekly, short, session="one", spent=1000, **changes):
    """A status line input. A five-hour window at 100 ends at eleven, another one at two."""
    changes.setdefault("ends", END if short == 100 else at(14))
    return status(weekly, short, session=session, spent=spent, **changes)


def display(weekly=50, session="one", spent=1000, **changes):
    """The input once the five-hour window has ended: it is left out."""
    return claude(weekly, None, session, spent, **changes)


def answered(weekly=50, session="one", spent=2000, short=2, **changes):
    """After another answer, in the five-hour window that started when the limit ended."""
    return claude(weekly, short, session, spent, ends=AFTER_LIMIT, **changes)


def unmarked(weekly, short, ends=None):
    """From a host that passes neither the session nor the answer."""
    return {"rate_limits": claude(weekly, short, **({"ends": ends} if ends else {}))["rate_limits"]}


# ------------------------------------------------------------------ the steps of a course


def taken(packet, observed, *, run=None, kept=None, renewed=None):
    return ("taken", packet, observed, {"run": run, "kept": kept, "renewed": renewed})


def refused(packet, observed, reason=DUPLICATE, *, run=None):
    """Refused, and the capture file stays as it is."""
    return ("refused", packet, observed, {"run": run, "reason": reason})


def noted(packet, observed):
    """Refused as a repeat; only the event itself is noted."""
    return ("noted", packet, observed, {})


def checked(moment, held="", sent=(), seen=ON_HOLD):
    return ("checked", moment, held, list(sent), seen)


def freed(moment, reading, used):
    return checked(moment, sent=[(reading, used)], seen=CURRENT)


def waiting(moment):
    """The check finds no fresh reading and the agent stays on hold."""
    return checked(moment, STALE_READING)


def entered(used, moment):
    return ("entered", used, moment)


def limited(weekly=50, packet=None):
    """A session limit until eleven, read and reported at ten."""
    return [taken(packet or claude(weekly, 100), at(10)),
            checked(at(10), LIMIT, [(at(10), weekly)], PAUSED)]


async def follow(world, host, steps):
    for step in steps:
        if step[0] == "taken":
            _, packet, observed, expected = step
            assert host.send(packet, observed, run=expected["run"]) == "", observed
            if expected["kept"]:
                assert host.kept() == samples(*expected["kept"]), observed
            if expected["renewed"]:
                assert host.renewed_at() == expected["renewed"].isoformat(), observed
        elif step[0] == "refused":
            _, packet, observed, expected = step
            host.refuses(expected["reason"], packet, observed, run=expected["run"])
        elif step[0] == "noted":
            _, packet, observed, _ = step
            before = host.file()
            assert host.send(packet, observed) == DUPLICATE, observed
            after = host.file()
            assert len(after["answers"]) == len(before.get("answers", [])) + 1, observed
            assert {**after, "answers": None} == {**before, "answers": None}, observed
        elif step[0] == "checked":
            _, moment, held, sent, seen = step
            done = await check(world, moment)
            assert (done.held, done.sent, await observation(world)) == (
                held, [(reading.isoformat(), float(used)) for reading, used in sent], seen), moment
        else:
            _, used, moment = step
            world.clock.set(moment)
            async with world.factory() as db:
                await SupplierQuotaService(db).record_observation(world.account, SupplierObservationCreate(
                    window_key="weekly", used=Decimal(used), observed_at=moment, resets_at=WEEK_END))
            assert await observation(world) == CURRENT


DISPLAY = refused(display(), at(11, 1))
THREE_OCLOCK = [taken(claude(50, 10, "two", ends=END), at(10, 30)), taken(claude(57, 100), at(10, 45)),
                checked(at(10, 45), LIMIT, [(at(10, 45), 57)], PAUSED)]

# The recorded weekly figure and the course of one runtime, with the checks of its host.
COURSES = {
    "a display after a limit frees nobody, at once or eleven minutes later": (40, limited() + [
        DISPLAY, waiting(at(11, 1)), refused(display(), at(11, 12)), waiting(at(11, 12))]),
    "a display after a limit frees nobody at a first check eleven minutes later": (40, limited() + [
        DISPLAY, refused(display(), at(11, 12)), waiting(at(11, 12))]),
    "a display does not confirm a lower figure": (60, [
        taken(claude(55, 10, spent=2000, ends=END), at(10, 59)),
        refused(display(55, spent=2000), at(11, 1)), checked(at(11, 1), CONFIRM, seen=CURRENT),
        refused(display(55, spent=2000), at(11, 12)), checked(at(11, 12), STALE_READING, seen=CURRENT)]),
    "a display does not confirm a lower figure at a first check eleven minutes later": (60, [
        taken(claude(55, 10, spent=2000, ends=END), at(10, 59)),
        refused(display(55, spent=2000), at(11, 1)), refused(display(55, spent=2000), at(11, 12)),
        checked(at(11, 12), STALE_READING, seen=CURRENT)]),
    "a display after a reported limit does not confirm a lower figure": (60, limited(60) + [
        taken(claude(55, 99, spent=2000, ends=END), at(10, 59)),
        refused(display(55, spent=2000), at(11, 1)), checked(at(11, 1), WAIT)]),
    "the display of an idle session first": (57, THREE_OCLOCK + [
        refused(display(50, "two"), at(11, 1)), refused(display(57), at(11, 2)), waiting(at(11, 2))]),
    "the display of an idle session second": (57, THREE_OCLOCK + [
        refused(display(57), at(11, 1)), refused(display(50, "two"), at(11, 2)), waiting(at(11, 2))]),
    "a display from a host that passes no session": (40, limited(packet=unmarked(50, 100)) + [
        refused(unmarked(50, None), at(11, 1)), waiting(at(11, 1))]),
    "a display of a session that was never captured": (40, limited() + [
        noted(display(50, "two", 700), at(11, 1)), waiting(at(11, 1)),
        refused(display(50, "two", 700), at(11, 12))]),
    "more API time without another answer": (40, limited() + [
        DISPLAY, refused(display(spent=1400, tokens=1000), at(11, 12)), waiting(at(11, 13))]),
    "a left-out window renews no reading before its end": (50, [
        taken(claude(50, 10), at(10)), refused(display(), at(10, 20)), checked(at(10, 21), STALE_READING, seen=CURRENT)]),
    "a limit reading that was not yet checked": (40, limited() + [
        taken(claude(51, 100, spent=2000), at(10, 55)), refused(display(51, spent=2000), at(11, 1)),
        checked(at(11, 2), WAIT), checked(at(11, 3), WAIT)]),
    "a limit reading that was never checked": (40, [
        taken(claude(51, 100, spent=2000), at(10, 55)), refused(display(51, spent=2000), at(11, 1)),
        checked(at(11, 2), LIMIT, [(at(10, 55), 51)]), checked(at(11, 3), WAIT)]),
    "not told apart: three sessions whose weekly figures all differ": (57, [
        taken(claude(55, 10, "a", ends=END), at(10, 30)), taken(claude(57, 100, "b"), at(10, 45)),
        checked(at(10, 45), LIMIT, [(at(10, 45), 57)], PAUSED), taken(display(50, "c"), at(11, 1)),
        taken(display(55, "a"), at(11, 2)), freed(at(11, 2), at(11, 2), 55)]),
    "not told apart: a status line run that the capture never saw": (40, limited() + [
        taken(display(spent=1200), at(11, 1)), freed(at(11, 1), at(11, 1), 50)]),
    "not told apart: a new capture file": (40, [taken(display(), at(11, 1)), freed(at(11, 1), at(11, 1), 50)]),
    "not told apart: the last answer shows the figures of the earlier kept reading": (57, [
        taken(claude(57, 98, ends=END), at(10, 40)), taken(claude(57, 100, "two"), at(10, 45)),
        checked(at(10, 45), LIMIT, [(at(10, 45), 57)], PAUSED),
        refused(claude(57, 98, spent=2000, ends=END), at(10, 47)), refused(display(57, "two"), at(11, 1)),
        taken(display(57, spent=2000), at(11, 1)), freed(at(11, 2), at(11, 1), 57)]),
    "not told apart: the event of the last answer arrives too late": (57, [
        taken(claude(57, 97, ends=END), at(10, 40)), taken(claude(57, 100, "two"), at(10, 45)),
        checked(at(10, 45), LIMIT, [(at(10, 45), 57)], PAUSED),
        refused(claude(57, 98, spent=2000, ends=END), at(10, 44), NEWER, run=at(10, 46)),
        taken(display(57, spent=2000), at(11, 1)), freed(at(11, 2), at(11, 1), 57)]),
    "more API time after an answer": (40, limited() + [
        DISPLAY, taken(answered(), at(11, 5)), refused(answered(spent=2400, tokens=2000), at(11, 16)),
        waiting(at(11, 17))]),
    # The first genuine reading after the limit.
    "the next answer with the same week": (40, limited() + [
        DISPLAY, taken(answered(), at(11, 5), kept=[(at(10), 50), (at(11, 5), 50)]), freed(at(11, 6), at(11, 5), 50)]),
    "the next answer with another week": (40, limited() + [
        DISPLAY, taken(answered(51), at(11, 5)), freed(at(11, 6), at(11, 5), 51)]),
    "a new session with the same week": (40, limited() + [
        DISPLAY, taken(answered(50, "two", 500), at(11, 5)), freed(at(11, 6), at(11, 5), 50)]),
    "a new session with another week": (40, limited() + [
        DISPLAY, taken(answered(52, "two", 500), at(11, 5)), freed(at(11, 6), at(11, 5), 52)]),
    "the next answer when the display was missed": (40, limited() + [
        taken(answered(), at(11, 5)), freed(at(11, 6), at(11, 5), 50)]),
    "the next answer checked too late": (40, limited() + [
        DISPLAY, taken(answered(), at(11, 5)), waiting(at(11, 16)),
        taken(answered(spent=3000), at(11, 16), renewed=at(11, 16)), freed(at(11, 17), at(11, 16), 50)]),
    "a process that holds figures before its first answer": (40, limited() + [
        refused({**display(50, "two"), "context_window": {"current_usage": None}}, at(11, 1)), waiting(at(11, 1)),
        taken(answered(50, "two", 1300), at(11, 5)), freed(at(11, 6), at(11, 5), 50)]),
    "an answer without a five-hour window": (40, limited() + [
        DISPLAY, taken(display(spent=2000), at(11, 5)), freed(at(11, 6), at(11, 5), 50)]),
    "the second answer of a new session without a five-hour window": (40, limited() + [
        DISPLAY, noted(display(50, "two", 500), at(11, 5)), waiting(at(11, 6)),
        taken(display(50, "two", 900), at(11, 7)), freed(at(11, 8), at(11, 7), 50)]),
    "a lower week needs two readings after the display": (50, limited() + [
        DISPLAY, taken(answered(49), at(11, 5)), checked(at(11, 6), CONFIRM),
        taken(answered(49, spent=3000, short=3), at(11, 7)), freed(at(11, 8), at(11, 7), 49)]),
    # What is accepted, refused and confirmed as before.
    "a plan without a five-hour window": (40, [
        taken(display(), at(10)), taken(display(spent=2000), at(10, 20), renewed=at(10, 20)),
        freed(at(10, 21), at(10, 20), 50)]),
    "the file of a renewed reading": (40, [
        taken(claude(50, 10), at(10, 5)), taken(claude(52, 10, spent=2000), at(10, 10)),
        taken(claude(52, 10, spent=3000), at(10, 20), renewed=at(10, 20)), refused(display(52, spent=3000), at(10, 22)),
        freed(at(10, 22), at(10, 20), 52)]),
    # A check that follows a refused display decides by the two readings from before it.
    "confirmed where a taken display would have held": (60, [
        taken(claude(55, 10), at(10, 5)), taken(claude(57, 10, "two"), at(10, 7)), refused(display(55), at(10, 8)),
        freed(at(10, 9), at(10, 7), 57)]),
    "held where a taken display would have confirmed": (60, [
        taken(claude(57, 10), at(10, 5)), taken(claude(55, 10, "two"), at(10, 7)), refused(display(57), at(10, 8)),
        checked(at(10, 9), CONFIRM, seen=CURRENT)]),
    "confirmed by the next reading where a taken display would have held": (60, [
        taken(claude(57, 10), at(10, 4)), taken(claude(55, 10, "two"), at(10, 5)), refused(display(57), at(10, 6)),
        taken(claude(56, 10, "two", 2000), at(10, 7)), freed(at(10, 8), at(10, 7), 56)]),
    # A host without the fields that tell one answer from another.
    "without a session: the next answer": (40, limited(packet=unmarked(50, 100)) + [
        refused(unmarked(50, None), at(11, 1)), taken(unmarked(50, 2, AFTER_LIMIT), at(11, 5)),
        freed(at(11, 6), at(11, 5), 50)]),
    "without a session: the next answer checked too late": (40, limited(packet=unmarked(50, 100)) + [
        taken(unmarked(50, 2, AFTER_LIMIT), at(11, 5)), waiting(at(11, 16)),
        refused(unmarked(50, 2, AFTER_LIMIT), at(11, 20)), waiting(at(11, 21)),
        taken(unmarked(50, 3, AFTER_LIMIT), at(11, 22)), freed(at(11, 23), at(11, 22), 50)]),
    "without a session: an admin ends the hold": (40, limited(packet=unmarked(50, 100)) + [
        refused(unmarked(50, None), at(11, 5)), waiting(at(11, 6)), entered(51, at(11, 7))]),
}


@pytest.mark.parametrize("name", COURSES)
async def test_a_course_at_the_end_of_a_window(world, team, name):
    recorded, steps = COURSES[name]
    await follow(world, await team(recorded), steps)


# ------------------------------------------------------------------ files of an earlier version


@pytest.mark.parametrize(("name", "steps"), [
    ("claude-code, one reading", [
        noted(display(), at(10, 5)), refused(display(), at(10, 6)),
        taken(display(spent=2000), at(10, 8), kept=[(at(10), 50), (at(10, 8), 50)])]),
    ("claude-code, two readings", [
        noted(display(55), at(10, 7)), refused(display(56), at(10, 8)),
        taken(display(57), at(10, 9), kept=[(at(10, 6), 56), (at(10, 9), 57)])]),
    ("claude-code, a display taken", [refused(display(), at(11, 12))]),
], ids=["one reading", "two readings", "a display already taken"])
async def test_a_file_of_an_earlier_version_goes_on_working(world, team, name, steps):
    host = await team(60)
    earlier_file(host, name)
    await follow(world, host, steps)


def test_a_week_that_neither_kept_reading_has_counts_as_before(feed):
    for number, other in enumerate((display(56, "two"), display(54, "two"), display(55, "two", resets=OTHER_END))):
        feed.path = feed.path.with_name(f"week-{number}.json")
        assert feed.send(claude(55, 10), at(10, 5)) == ""
        assert feed.send(other, at(10, 6)) == ""
        assert [moment for moment, _ in feed.kept()] == [at(10, 5).isoformat(), at(10, 6).isoformat()]


def test_events_with_a_five_hour_window_and_older_ones_are_judged_as_before(feed):
    assert feed.send(claude(55, 10), at(10, 5)) == ""
    feed.refuses(NEWER, display(55), at(10, 4), run=at(10, 6))
    assert feed.send(claude(55, 10, spent=2000, ends=LATER), at(10, 6)) == ""
    assert feed.send(claude(55, 11, spent=3000, ends=LATER), at(10, 7)) == ""
    feed.refuses(PASSED, claude(55, 11, spent=3000, ends=at(10)), at(10, 8))


def test_the_end_of_the_week_records_nothing(feed):
    before, after = WEEK_END - timedelta(minutes=1), WEEK_END + timedelta(minutes=1)
    short = after + timedelta(hours=3)
    assert feed.send(claude(50, 10, ends=short), before) == ""
    no_week = claude(50, 10, ends=short)
    del no_week["rate_limits"]["seven_day"]
    nothing = display()
    del nothing["rate_limits"]
    feed.refuses(NO_WEEK, no_week, after)
    feed.refuses(NO_WEEK, nothing, after)
    feed.refuses(PASSED, claude(50, 10, ends=short), after)


def test_the_end_of_the_week_records_nothing_for_antigravity(feed):
    feed.harness = "antigravity"
    before, after = WEEK_END - timedelta(minutes=1), WEEK_END + timedelta(minutes=1)
    short = after + timedelta(hours=3)
    assert feed.send(usage_report(50, 1.1, ends=short), before) == ""
    no_week = usage_report(50, 2.2, ends=short)
    del no_week["command"]["data"]["groups"][0]["buckets"][0]
    feed.refuses(NO_BUCKET, no_week, after)
    feed.refuses(PASSED, usage_report(50, 3.3, ends=short), after)


def test_a_process_before_its_first_answer_and_without_figures_records_nothing(feed):
    nothing = display(50, "two", 0)
    del nothing["rate_limits"]
    feed.refuses(NO_WEEK, nothing, at(11, 1))
    assert feed.content() is None


def test_the_note_of_a_display_adds_nothing_that_an_earlier_version_does_not_read(feed):
    assert feed.send(claude(50, 10), at(10)) == ""
    keys = set(feed.file())
    assert feed.send(display(50, "two", 700), at(10, 5)) == DUPLICATE
    assert set(feed.file()) == keys == {"binding", "mapping", "samples", "fingerprints", "answers"}
    assert (len(feed.file()["answers"]), feed.kept()) == (2, samples((at(10), 50)))


# ------------------------------------------------------------------ other runtimes


@pytest.mark.parametrize(("bucket", "expected"), [("without a reset time", ""), ("with its passed reset", PASSED)])
async def test_an_antigravity_report_after_the_five_hour_window(world, team, bucket, expected):
    """Its command prints a report only when the host runs it, so another report is a new reading."""
    host = await team(40, "antigravity")
    assert host.send(usage_report(50, 1.1, short=100, ends=END), at(10)) == ""
    await follow(world, host, [checked(at(10), LIMIT, [(at(10), 50)], PAUSED)])
    report = usage_report(50, 2.2, short=0, ends=END)
    if not expected:
        del report["command"]["data"]["groups"][0]["buckets"][1]["reset_time"]
    assert host.send(report, at(11, 1)) == expected
    await follow(world, host, [waiting(at(11, 1)) if expected else freed(at(11, 1), at(11, 1), 50)])


async def test_a_portable_event_is_taken_at_its_word(world, team):
    """It carries its own time, so the runtime has to send one only for figures that it has read."""
    host = await team(40, "pi")

    def packet(observed, **stop):
        return {"harness": "pi", "observed_at": observed.isoformat(), **stop,
                "windows": [{"key": "weekly", "used_percent": "50", "resets_at": WEEK_END.isoformat()}]}

    assert host.send(packet(at(10), session_limited_until=END.isoformat()), at(10), "--portable") == ""
    await follow(world, host, [checked(at(10), LIMIT, [(at(10), 50)], PAUSED)])
    assert host.send(packet(at(11, 1)), at(11, 1), "--portable") == ""
    await follow(world, host, [freed(at(11, 2), at(11, 1), 50)])


# ------------------------------------------------------------------ generated histories


class Expected:
    """The rules of a Claude Code capture, restated: what each event gets and what the file then holds."""

    def __init__(self):
        self.kept, self.noted, self.renewed, self.cases = [], [], None, Counter()

    def send(self, observed, session, spent, tokens, marked, week, short):
        figures, mark = (week, short), (session, spent, tokens) if marked else None
        if mark and (mark, figures) in self.noted:
            return DUPLICATE
        newest = self.renewed or (self.kept[-1][0] if self.kept else None)
        earlier = [item for item, _ in self.noted if mark and item[0] == session]
        answer = bool(earlier) and spent > max(item[1] for item in earlier) and tokens not in [item[2] for item in earlier]
        note = ([(mark, figures)] if mark else [])
        if self.kept and figures == self.kept[-1][1]:
            if mark and observed > newest and (not earlier or answer):
                self.noted = (self.noted + note)[-16:]
                if answer:
                    self.renewed = observed
                    return ""
            return DUPLICATE
        if figures in [kept for _, kept in self.kept]:
            return DUPLICATE
        if self.kept and newest >= observed:
            return NEWER
        weeks = [kept[0] for _, kept in self.kept]
        if short is None and week in weeks and not answer:
            self.cases["no sign" if not mark else "first of its session" if not earlier else "no other answer"] += 1
            self.cases["the earlier week only" if week != weeks[-1] else "the latest week"] += 1
            if mark and not earlier:
                self.noted = (self.noted + note)[-16:]
            return DUPLICATE
        if short is None and week in weeks:
            self.cases["another answer"] += 1
        self.noted = (self.noted + note)[-16:]
        self.kept, self.renewed = (self.kept[-1:] + [(observed, figures)]), None
        return ""


def events(source: random.Random):
    """Answers, calls that only add API time, earlier displays again with or without their window, late events."""
    now, seen = at(9, 5), []
    sessions = {"one": [0, 0, None], "two": [0, 0, None]}  # API time, tokens of the last answer, its figures.
    for _ in range(14):
        now += timedelta(minutes=source.choice([1, 1, 2, 3, 6, 11]))
        figures = (source.choice([55, 56, 57]), source.choice([10, 11, None, None]), source.choice([WEEK_END] * 2 + [OTHER_END]))
        kind = source.choice(["answer"] * 3 + ["helper", "repeat", "late", "cut", "cut"]) if seen else "answer"
        observed = now - timedelta(minutes=source.choice([1, 2, 5])) if kind == "late" else now
        if kind in ("repeat", "cut"):
            event = source.choice(seen)
            if kind == "cut":
                event = {**event, "short": None}
        else:
            name = source.choice(["one", "one", "two"])
            state = sessions[name]
            state[0] += 100
            if kind != "helper" or state[2] is None:
                state[1], state[2] = state[0], figures
            weekly, short, resets = state[2]
            event = {"session": name, "spent": state[0], "tokens": state[1], "marked": source.random() > 0.15,
                     "weekly": weekly, "short": short, "resets": resets}
        seen.append(event)
        yield now, observed, event


def test_generated_histories_follow_the_rules(feed):
    cases = Counter()
    for seed in range(120):
        feed.path.unlink(missing_ok=True)
        expected = Expected()
        for now, observed, event in events(random.Random(seed)):
            packet = claude(event["weekly"], event["short"], event["session"], event["spent"], ends=END + timedelta(hours=2),
                            tokens=event["tokens"], resets=event["resets"])
            if not event["marked"]:
                packet = {"rate_limits": packet["rate_limits"]}
            want = expected.send(observed, event["session"], event["spent"], event["tokens"], event["marked"],
                                 (event["weekly"], event["resets"]), event["short"])
            assert feed.send(packet, observed, run=now) == want, (seed, observed)
            if expected.kept:
                data = feed.file()
                assert feed.kept() == samples(*[(moment, figures[0][0]) for moment, figures in expected.kept]), seed
                assert data.get("renewed_at") == (expected.renewed and expected.renewed.isoformat()), seed
                assert len(data.get("answers", [])) == len(expected.noted), seed
        cases += expected.cases
    assert set(cases) == {"no sign", "first of its session", "no other answer", "another answer",
                          "the latest week", "the earlier week only"}, cases


# ------------------------------------------------------------------ two processes, and an end at the write of the note


def test_a_second_capture_during_the_note_of_a_display_writes_nothing(feed):
    assert feed.send(claude(50, 10), at(10)) == ""
    before, moment = feed.content(), at(10, 5)
    with capturing(feed.argv(moment), json.dumps(display(50, "two", 700)).encode(), moment, "hold") as first:
        assert first.message() == HELD
        with capturing(feed.argv(moment), json.dumps(claude(53, 10, spent=5000)).encode(), moment) as other:
            code, out, err = other.message()
            assert (code, out, err.strip()) == (2, "", f"HOLD: {BUSY}") and other.exit_code() == 0
        assert feed.content() == before and feed.read(moment)[0].observed == at(10)
        first.release()
        code, _, err = first.message()
        assert (code, err.strip()) == (2, f"HOLD: {DUPLICATE}") and first.exit_code() == 0
    assert (len(feed.file()["answers"]), feed.kept()) == (2, samples((at(10), 50)))


def test_a_process_that_ends_at_the_note_of_a_display_leaves_the_old_file(feed):
    assert feed.send(claude(50, 10), at(10)) == ""
    before, moment, packet = feed.content(), at(10, 5), display(50, "two", 700)
    with capturing(feed.argv(moment), json.dumps(packet).encode(), moment, "before") as ended:
        assert ended.message() is None and ended.exit_code() == ENDED
    assert feed.content() == before
    assert feed.send(packet, moment) == DUPLICATE
    assert (len(feed.file()["answers"]), feed.kept()) == (2, samples((at(10), 50)))
