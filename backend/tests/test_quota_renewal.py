"""A native status event with unchanged figures renews a quota reading only after another answer of the runtime."""

from collections import Counter
from datetime import timedelta
from io import BytesIO
import json
from pathlib import Path
import random
from types import SimpleNamespace

import pytest
from sqlalchemy import event

from app.cli import iteration_publish, subscription_sources
from app.cli.iteration_ci import Hold
from app.models.supplier_quota import SupplierQuotaLedgerEntry
from tests.support.quota_capture_child import ENDED, HELD, capturing
from tests.support.quota_world import DAY, ORIGIN, START, World, clock_time
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_quota_observation import clock  # noqa: F401
from tests.test_supplier_capacity import clock as supplier_clock, run_clock  # noqa: F401
from tests.test_supplier_quota import _store


def at(hour: int, minute: int = 0):
    return clock_time(hour) + timedelta(minutes=minute)


WEEK_END = START + 3 * DAY
EARLY_END = WEEK_END + 4 * DAY  # A later week end before the old one has passed.
OTHER_END = WEEK_END + DAY
AFTER_LIMIT = at(16)  # The five-hour window that starts when the limit of eleven o'clock has ended.
NOON_END = at(14)

DUPLICATE = "Duplicate supplier observation"
NEWER = "A newer or duplicate observation already exists"
STALE_EVENT = "Stale or future runtime event"
OTHER_PROFILE = "Use a separate capture file for each subscription profile"
BUSY = "Publication journal is busy or unavailable; resume with the same journal"
STALE_READING = "Stale or future observation"
CONFIRM = "Confirm the new window or the lower usage with a second fresh status event"
LIMIT = f"Supplier limit reached. Recheck at {at(11).isoformat()}"
FILES = json.loads((Path(__file__).parent / "fixtures" / "quota-captures.json").read_text())


def status(weekly, short=10, *, session="one", spent=1000, tokens=None, ends=NOON_END, resets=WEEK_END):
    """What Claude Code passes to a status line command. ``short`` is nothing when its window is left out."""
    limits = {"seven_day": {"used_percentage": weekly, "resets_at": int(resets.timestamp())}}
    if short is not None:
        limits["five_hour"] = {"used_percentage": short, "resets_at": int(ends.timestamp())}
    usage = {"input_tokens": spent if tokens is None else tokens, "output_tokens": 5,
             "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
    return {"session_id": session, "cost": {"total_api_duration_ms": spent, "total_duration_ms": spent * 7},
            "context_window": {"current_usage": usage}, "rate_limits": limits}


def usage_report(weekly, seconds, *, short=2, ends=NOON_END):
    """What one run of the Antigravity usage command prints."""
    buckets = [{"id": "a-weekly", "window": "weekly", "remaining_fraction": (100 - weekly) / 100,
                "reset_time": WEEK_END.isoformat()},
               {"id": "a-5h", "window": "5h", "remaining_fraction": (100 - short) / 100, "reset_time": ends.isoformat()}]
    return {"status": "SUCCESS", "num_turns": 0, "conversation_id": "example-conversation", "duration_seconds": seconds,
            "command": {"name": "usage", "data": {"groups": [{"buckets": buckets}]}}}


class Feed:
    """The host that passes events to quota-capture at a chosen time."""

    def __init__(self, folder, monkeypatch, capsys, *, actor=7, account=8, harness="claude-code"):
        self.monkeypatch, self.capsys = monkeypatch, capsys
        self.actor, self.account, self.harness = actor, account, harness
        self.profile, self.path, self.now = folder / "profile.toml", folder / "capture.json", START
        if not self.profile.exists():
            self.profile.write_text(f'base_url = "{ORIGIN}"\n')

    def argv(self, observed, *options, actor=None, account=None, harness=None, profile=None, path=None):
        harness = harness or self.harness
        if harness == "antigravity" and not options:
            options = ("--window", "a-weekly=weekly")
        return ["quota-capture", "--instance-profile", str(profile or self.profile), "--actor-id", str(actor or self.actor),
                "--account-id", str(account or self.account), "--harness", harness, "--observed-at", observed.isoformat(),
                "--readings", str(path or self.path), *options]

    def send(self, packet, observed, *options, run=None, **target):
        """The reason of a hold, or nothing."""
        self.now = run or observed
        self.monkeypatch.setattr(subscription_sources.sys, "stdin",
                                 SimpleNamespace(buffer=BytesIO(json.dumps(packet).encode())))
        self.capsys.readouterr()
        code = iteration_publish.main(self.argv(observed, *options, **target))
        printed = self.capsys.readouterr()
        assert (code, printed.out) == ((2, "") if printed.err else (0, "")), printed
        return printed.err.strip().removeprefix("HOLD: ")

    def refuses(self, reason, packet, observed, *options, **target):
        """The event is refused and the file stays as it is."""
        before = self.content()
        assert self.send(packet, observed, *options, **target) == reason
        assert self.content() == before

    def content(self):
        return self.path.read_bytes() if self.path.exists() else None

    def file(self):
        return json.loads(self.path.read_text())

    def kept(self):
        return [(sample["observed_at"], float(sample["windows"][0]["used_percent"])) for sample in self.file()["samples"]]

    def renewed_at(self):
        return self.file().get("renewed_at")

    def read(self, moment):
        return subscription_sources.captured_reader(
            self.path, self.actor, self.account, self.harness, instance=ORIGIN, clock=lambda: moment)


def samples(*readings):
    return [(moment.isoformat(), float(used)) for moment, used in readings]


@pytest.fixture
def feed(tmp_path, monkeypatch, capsys):
    made = Feed(tmp_path, monkeypatch, capsys)
    monkeypatch.setattr(subscription_sources, "now_utc", lambda: made.now)
    return made


# ------------------------------------------------------------------ with the service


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


@pytest.fixture
def team(world, monkeypatch, capsys):
    """Open the subscription with a recorded weekly figure, and give the host of its events."""
    async def open_account(recorded=40, harness="claude-code"):
        world.harness, world.instance, world.capture_file = harness, ORIGIN, world.path / "capture.json"
        await world.open(WEEK_END, recorded=recorded)
        world.argv()  # Writes the profile that both commands read.
        host = Feed(world.path, monkeypatch, capsys, actor=world.actor, account=world.account, harness=harness)
        monkeypatch.setattr(subscription_sources, "now_utc", world.clock.now)
        send = host.send

        def at_world_time(packet, observed, *options, run=None, **target):
            world.clock.set(run or observed)
            return send(packet, observed, *options, run=run, **target)

        host.send = at_world_time
        return host

    return open_account


async def check(world, moment, *options):
    """The reason of a hold or nothing, what was sent, and the time of the reading that the command names."""
    before = len(world.requests)
    result = await world.command(moment, "--report", *options)
    sent = [(body["observed_at"], float(body["windows"][0]["used_percent"]))
            for method, _, body in world.requests[before:] if method != "GET"]
    printed = [json.loads(line) for line in result.out.splitlines() if line.startswith("{")]
    return SimpleNamespace(held=result.err.strip().removeprefix("HOLD: "), sent=sent,
                           observed=printed[-1].get("observed_at") if printed else None, code=result.code)


async def observation(world):
    seen = (await world.capacity())["observation"]
    return seen["state"], seen.get("reason")


def limit_course(harness):
    """The events at the limit of ten o'clock, after it, and a later one with the figures of the second."""
    if harness == "claude-code":
        def later(number, *, session="one"):
            return status(51, 2, session=session, spent=number, ends=AFTER_LIMIT)

        return status(50, 100, ends=at(11)), later(2000), later
    return (usage_report(50, 1.1, short=100, ends=at(11)), usage_report(51, 2.2, ends=AFTER_LIMIT),
            lambda number, **_: usage_report(51, number / 1000, ends=AFTER_LIMIT))


async def limit_is_over(world, team, harness="claude-code", recorded=40):
    """A session limit was reported, and the first reading after it is eleven minutes old at the next check."""
    host = await team(recorded, harness)
    first, second, later = limit_course(harness)
    assert host.send(first, at(10)) == ""
    assert (await check(world, at(10))).held == LIMIT
    assert host.send(second, at(11, 5)) == ""
    stale = await check(world, at(11, 16))
    assert (stale.held, stale.sent) == (STALE_READING, [])
    assert await observation(world) == ("reset", "session_limited")
    return host, later


@pytest.mark.parametrize("harness", ["claude-code", "antigravity"])
async def test_equal_figures_after_a_session_limit_renew_the_reading(world, team, harness):
    host, later = await limit_is_over(world, team, harness)
    before = host.file()
    assert host.send(later(3000), at(11, 16)) == ""
    assert host.renewed_at() == at(11, 16).isoformat()
    assert (host.file()["samples"], host.file()["fingerprints"]) == (before["samples"], before["fingerprints"])
    done = await check(world, at(11, 17))
    assert (done.code, done.sent) == (0, [(at(11, 16).isoformat(), 51.0)])
    assert (await observation(world))[0] == "current"


async def test_each_later_answer_moves_the_time_again(world, team):
    host, later = await limit_is_over(world, team)
    assert host.send(later(3000), at(11, 16)) == ""
    assert (await check(world, at(11, 17))).sent == [(at(11, 16).isoformat(), 51.0)]
    kept = host.kept()
    assert host.send(later(4000), at(11, 40)) == ""
    assert (host.renewed_at(), host.kept()) == (at(11, 40).isoformat(), kept)
    done = await check(world, at(11, 41))
    # WorkChord has these figures, so nothing is sent.
    assert (done.code, done.sent, done.observed) == (0, [], at(11, 40).isoformat())


async def test_a_new_session_renews_with_its_second_answer(world, team):
    host, later = await limit_is_over(world, team)
    before = host.file()
    assert host.send(later(500, session="two"), at(11, 16)) == DUPLICATE
    after = host.file()
    assert len(after["answers"]) == len(before["answers"]) + 1
    assert {**after, "answers": before["answers"]} == before
    assert (await check(world, at(11, 17))).held == STALE_READING
    assert await observation(world) == ("reset", "session_limited")
    assert host.send(later(900, session="two"), at(11, 18)) == ""
    assert host.renewed_at() == at(11, 18).isoformat()
    done = await check(world, at(11, 19))
    assert (done.code, done.sent) == (0, [(at(11, 18).isoformat(), 51.0)])
    assert (await observation(world))[0] == "current"


async def test_unchanged_figures_keep_a_reading_fresh(world, team):
    host = await team(50)
    assert host.send(status(50, 2), at(10)) == ""
    assert host.send(status(50, 2, spent=2000), at(10, 20)) == ""
    done = await check(world, at(10, 21))
    assert (done.code, done.sent, done.observed) == (0, [], at(10, 20).isoformat())


async def test_more_api_time_without_another_answer_renews_nothing_after_a_limit(world, team):
    host = await team(40)
    assert host.send(status(50, 100, ends=at(11)), at(10)) == ""
    assert (await check(world, at(10))).held == LIMIT
    # The runtime leaves the ended window out and shows the weekly figure from before the limit.
    host.refuses(DUPLICATE, status(50, None), at(11, 1))
    helper = status(50, None, spent=1400, tokens=1000)
    host.refuses(DUPLICATE, helper, at(11, 12))
    assert (await check(world, at(11, 13))).held == STALE_READING
    assert await observation(world) == ("reset", "session_limited")
    # The same after an answer: more API time with the token counts of that answer renews nothing.
    assert host.send(status(50, 2, spent=2000, ends=AFTER_LIMIT), at(11, 14)) == ""
    host.refuses(DUPLICATE, status(50, 2, spent=2400, tokens=2000, ends=AFTER_LIMIT), at(11, 25))
    assert (await check(world, at(11, 26))).held == STALE_READING
    assert await observation(world) == ("reset", "session_limited")


async def test_one_event_for_each_session_renews_nothing(world, team):
    host, later = await limit_is_over(world, team)
    for minute, session in ((17, "two"), (18, "three")):
        noted = len(host.file()["answers"])
        assert host.send(later(500, session=session), at(11, minute)) == DUPLICATE
        assert len(host.file()["answers"]) == noted + 1
    assert (await check(world, at(11, 19))).held == STALE_READING
    assert host.send(status(52, 2, session="four", spent=500, ends=AFTER_LIMIT), at(11, 20)) == ""
    done = await check(world, at(11, 21))
    assert (done.code, done.sent) == (0, [(at(11, 20).isoformat(), 52.0)])


async def test_a_renewed_reading_is_a_new_boundary_measurement(world, team):
    host = await team(50)
    assert host.send(status(50, 2), at(10)) == ""
    assert (await check(world, at(10, 1), "--boundary")).sent == [(at(10).isoformat(), 50.0)]
    assert host.send(status(50, 2, spent=2000), at(10, 8)) == ""
    done = await check(world, at(10, 9), "--boundary")
    assert (done.code, done.sent) == (0, [(at(10, 8).isoformat(), 50.0)])


# Events of one session: (minute after ten, weekly figure, five-hour figure, week end). The API time rises with each.
# Then the minute of the check, and its hold or the minute and figure that it reports.
CONFIRMATIONS = {
    "an early reset with two readings": (60, [(5, 5, 10, EARLY_END), (6, 6, 10, EARLY_END)], 7, (6, 6)),
    "an early reset with one reading": (60, [(5, 5, 10, EARLY_END)], 7, CONFIRM),
    "an early reset that is renewed": (60, [(5, 5, 10, EARLY_END), (20, 5, 10, EARLY_END)], 21, CONFIRM),
    "a lower figure that is renewed": (60, [(5, 55, 10, WEEK_END), (6, 55, 10, WEEK_END)], 7, CONFIRM),
    "a lower pair that is renewed": (60, [(5, 55, 10, WEEK_END), (6, 56, 10, WEEK_END), (8, 56, 10, WEEK_END)], 9,
                                     (8, 56)),
    "a lower pair that is renewed late": (60, [(5, 55, 10, WEEK_END), (6, 56, 10, WEEK_END), (20, 56, 10, WEEK_END)], 21,
                                          CONFIRM),
    "a second figure below the first": (60, [(5, 55, 10, WEEK_END), (6, 54, 10, WEEK_END), (8, 54, 10, WEEK_END)], 9,
                                        CONFIRM),
    "a higher figure that is renewed": (40, [(5, 55, 10, WEEK_END), (20, 55, 10, WEEK_END)], 21, (20, 55)),
    "only the five-hour figure differs": (60, [(5, 55, 10, WEEK_END), (6, 55, 11, WEEK_END)], 7, (6, 55)),
    "the earlier figures again": (60, [(5, 55, 10, WEEK_END), (6, 56, 10, WEEK_END), (8, 55, 10, WEEK_END)], 9, (6, 56)),
    "the earlier reading keeps its time": (60, [(0, 55, 10, WEEK_END), (9, 55, 10, WEEK_END), (11, 56, 10, WEEK_END)], 12,
                                           CONFIRM),
}


@pytest.mark.parametrize("name", CONFIRMATIONS)
async def test_a_reading_is_confirmed_only_by_two_different_ones(world, team, name):
    recorded, events, minute, expected = CONFIRMATIONS[name]
    host = await team(recorded)
    for number, (when, weekly, short, resets) in enumerate(events, 1):
        answer = host.send(status(weekly, short, spent=1000 * number, resets=resets), at(10, when))
        assert answer == (DUPLICATE if name == "the earlier figures again" and number == 3 else "")
    done = await check(world, at(10, minute))
    if isinstance(expected, str):
        assert (done.held, done.sent) == (expected, [])
    else:
        assert (done.code, done.sent) == (0, [(at(10, expected[0]).isoformat(), float(expected[1]))])


async def test_a_renewal_does_not_confirm_a_changed_reset_time(world, team):
    host = await team(60)
    assert host.send(status(55), at(10, 5)) == ""
    assert host.send(status(55, spent=2000, resets=OTHER_END), at(10, 6)) == ""
    assert (await check(world, at(10, 7))).held == CONFIRM
    assert host.send(status(55, spent=3000, resets=OTHER_END), at(10, 8)) == ""
    again = await check(world, at(10, 9))
    assert (again.held, again.sent) == (CONFIRM, [])


async def test_a_renewed_report_leaves_the_earlier_reading_in_place(world, team):
    host = await team(60, "antigravity")
    assert host.send(usage_report(55, 1.1), at(10, 5)) == ""
    assert host.send(usage_report(55, 2.2), at(10, 6)) == ""
    assert (await check(world, at(10, 7))).held == CONFIRM
    assert host.send(usage_report(56, 3.3), at(10, 8)) == ""
    assert (await check(world, at(10, 9))).sent == [(at(10, 8).isoformat(), 56.0)]


async def test_a_lower_figure_after_a_limit_still_needs_two_readings(world, team):
    host = await team(50)
    assert host.send(status(50, 100, ends=at(11)), at(10)) == ""
    assert (await check(world, at(10))).held == LIMIT
    assert host.send(status(49, 2, spent=2000, ends=AFTER_LIMIT), at(11, 5)) == ""
    assert (await check(world, at(11, 16))).held == STALE_READING
    assert host.send(status(49, 2, spent=3000, ends=AFTER_LIMIT), at(11, 16)) == ""
    done = await check(world, at(11, 17))
    assert (done.held, done.sent) == (CONFIRM, [])


@pytest.mark.parametrize(("first", "second", "third", "expected"), [
    (55, 56, 57, (7, 57)),
    (57, 58, 56, CONFIRM),
], ids=["confirms the two readings of the other session", "no longer confirms"])
async def test_a_repeated_event_after_other_figures_changes_nothing(world, team, first, second, third, expected):
    host = await team(60)
    assert host.send(status(first), at(10, 5)) == ""
    assert host.send(status(second, session="two"), at(10, 6)) == ""
    assert host.send(status(third, session="two", spent=2000), at(10, 7)) == ""
    # The idle first session shows its figures again, with the time of the display.
    host.refuses(DUPLICATE, status(first), at(10, 8))
    done = await check(world, at(10, 9))
    if isinstance(expected, str):
        assert (done.held, done.sent) == (expected, [])
    else:
        assert done.sent == [(at(10, expected[0]).isoformat(), float(expected[1]))]


async def test_an_event_from_before_the_renewed_time_is_refused(world, team):
    host = await team(60)
    assert host.send(status(55), at(10, 5)) == ""
    assert host.send(status(55, spent=2000), at(10, 10)) == ""
    host.refuses(NEWER, status(56, spent=3000), at(10, 8), run=at(10, 11))
    assert (await check(world, at(10, 12))).held == CONFIRM
    assert host.send(status(56, spent=4000), at(10, 13)) == ""
    assert (await check(world, at(10, 14))).sent == [(at(10, 13).isoformat(), 56.0)]


def earlier_file(host, name):
    """A capture file that an earlier version wrote, for the actor and account of this run."""
    binding = {"account": host.account, "actor": host.actor, "harness": host.harness, "instance": ORIGIN}
    host.path.write_text(json.dumps({"binding": binding, **FILES[name]}, indent=2, sort_keys=True) + "\n")


async def test_a_file_with_one_reading_goes_on_working(world, team):
    host = await team(50)
    earlier_file(host, "claude-code, one reading")
    before = host.file()
    assert host.send(status(50, spent=2000), at(10, 20)) == DUPLICATE
    assert len(host.file()["answers"]) == 1
    assert {key: value for key, value in host.file().items() if key != "answers"} == before
    assert host.send(status(50, spent=3000), at(10, 21)) == ""
    assert host.renewed_at() == at(10, 21).isoformat()
    done = await check(world, at(10, 22))
    assert (done.code, done.sent) == (0, [])


async def test_a_file_with_two_readings_goes_on_working(world, team):
    host = await team(60)
    earlier_file(host, "claude-code, two readings")
    before = host.content()
    assert (await check(world, at(10, 7))).sent == [(at(10, 6).isoformat(), 56.0)]
    assert host.content() == before
    assert host.send(status(57, spent=3000), at(10, 8)) == ""
    assert host.kept() == samples((at(10, 6), 56), (at(10, 8), 57))


@pytest.mark.parametrize(("name", "old", "weekly", "first"), [
    ("antigravity, one reading", usage_report(50, 1.1), 50, 1.1),
    ("antigravity, two readings", None, 52, 3.3),
], ids=["one reading", "two readings"])
async def test_an_antigravity_file_goes_on_working(world, team, name, old, weekly, first):
    host = await team(60, "antigravity")
    earlier_file(host, name)
    before = host.file()
    repeat = old or usage_report(weekly, first)
    assert host.send(repeat, at(10, 20)) == DUPLICATE
    assert len(host.file()["answers"]) == 1
    assert {key: value for key, value in host.file().items() if key != "answers"} == before
    assert host.send(usage_report(weekly, first + 1.1), at(10, 21)) == ""
    assert (host.renewed_at(), host.file()["samples"]) == (at(10, 21).isoformat(), before["samples"])


# ------------------------------------------------------------------ what renews nothing


def renewed_once(feed):
    """Two readings, 50 and 52, the second renewed at twenty past ten."""
    assert feed.send(status(50), at(10, 5)) == ""
    assert feed.send(status(52, spent=2000), at(10, 10)) == ""
    assert feed.send(status(52, spent=3000), at(10, 20)) == ""
    assert (feed.kept(), feed.renewed_at()) == (samples((at(10, 5), 50), (at(10, 10), 52)), at(10, 20).isoformat())


def test_a_repeated_event_renews_nothing(feed):
    renewed_once(feed)
    feed.refuses(DUPLICATE, status(52, spent=3000), at(10, 20), run=at(10, 22))
    repaint = status(52, spent=3000)
    repaint["cost"]["total_duration_ms"] += 100
    feed.refuses(DUPLICATE, repaint, at(10, 22))
    feed.refuses(DUPLICATE, status(52, spent=2000), at(10, 10), run=at(10, 20))
    feed.refuses(DUPLICATE, status(50), at(10, 22))
    feed.refuses(STALE_EVENT, status(50), at(10, 5), run=at(10, 22))


def test_a_repeated_event_is_refused_after_two_other_figures(feed):
    for minute, weekly, spent in ((5, 50, 1000), (10, 52, 2000), (15, 54, 3000)):
        assert feed.send(status(weekly, spent=spent), at(10, minute)) == ""
    feed.refuses(DUPLICATE, status(50), at(10, 5), run=at(10, 15))
    feed.refuses(DUPLICATE, status(50), at(10, 17))


def test_a_repeated_report_is_refused_after_two_other_figures(feed):
    feed.harness = "antigravity"
    for minute, weekly, seconds in ((5, 50, 1.1), (10, 52, 2.2), (15, 54, 3.3)):
        assert feed.send(usage_report(weekly, seconds), at(10, minute)) == ""
    feed.refuses(DUPLICATE, usage_report(50, 1.1), at(10, 17))


@pytest.mark.parametrize(("weekly", "other_answer"), [(52, DUPLICATE), (53, NEWER)],
                         ids=["equal figures", "changed figures"])
def test_an_event_that_is_old_future_or_stale_renews_nothing(feed, weekly, other_answer):
    renewed_once(feed)
    feed.refuses(other_answer, status(weekly, spent=4000), at(10, 15), run=at(10, 22))
    feed.refuses(other_answer, status(weekly, spent=4000), at(10, 20), run=at(10, 22))
    feed.refuses(STALE_EVENT, status(weekly, spent=4000), at(10, 23), run=at(10, 22))
    feed.refuses(STALE_EVENT, status(weekly, spent=4000), at(10, 11), run=at(10, 22))


@pytest.mark.parametrize("weekly", [52, 53], ids=["equal figures", "changed figures"])
def test_an_event_of_another_profile_renews_nothing(feed, weekly, tmp_path):
    renewed_once(feed)
    elsewhere = tmp_path / "elsewhere.toml"
    elsewhere.write_text('base_url = "http://127.0.0.1:8009"\n')
    packet = status(weekly, spent=4000)
    for target in ({"actor": 9}, {"account": 9}, {"profile": elsewhere}):
        feed.refuses(OTHER_PROFILE, packet, at(10, 22), **target)
    feed.refuses(OTHER_PROFILE, packet, at(10, 22), "--window", "seven_day=other")
    feed.refuses(OTHER_PROFILE, usage_report(weekly, 9.9, short=10), at(10, 22), harness="antigravity")


def _without(name):
    packet = status(52, spent=4000)
    del packet[name]
    return packet


def _with(part, name, value):
    packet = status(52, spent=4000)
    if part:
        packet[part][name] = value
    else:
        packet[name] = value
    return packet


@pytest.mark.parametrize("packet", [
    _without("cost"), _without("session_id"), _without("context_window"), _with(None, "cost", None),
    _with(None, "cost", {}), _with(None, "cost", "4000"), _with(None, "session_id", ""), _with(None, "session_id", 7),
    _with(None, "context_window", None), _with("context_window", "current_usage", None),
    _with("context_window", "current_usage", {}), _with("context_window", "current_usage", [1]),
    _with("cost", "total_api_duration_ms", "4000"), _with("cost", "total_api_duration_ms", 4000.5),
    _with("cost", "total_api_duration_ms", True), _with("cost", "total_api_duration_ms", -1),
], ids=["no cost", "no session", "no context window", "cost is null", "cost is empty", "cost is a text",
        "session is empty", "session is a number", "context window is null", "usage is null", "usage is empty",
        "usage is a list", "time is a text", "time is a fraction", "time is true", "time is negative"])
def test_an_event_that_does_not_say_enough_renews_nothing(feed, packet):
    renewed_once(feed)
    feed.refuses(DUPLICATE, packet, at(10, 22))
    if packet.get("session_id") == "one":
        # Nor is it noted as the first event of another session.
        feed.refuses(DUPLICATE, {**packet, "session_id": "two"}, at(10, 22))


def test_a_lower_api_time_renews_nothing(feed):
    renewed_once(feed)
    feed.refuses(DUPLICATE, status(52, spent=2500), at(10, 22))


def test_two_sessions_cannot_renew_each_other_with_repaints(feed):
    renewed_once(feed)
    before = feed.file()
    assert feed.send(status(52, session="two", spent=500), at(10, 22)) == DUPLICATE
    after = feed.file()
    assert len(after["answers"]) == len(before["answers"]) + 1
    assert {**after, "answers": before["answers"]} == before
    feed.refuses(DUPLICATE, status(52, session="two", spent=500), at(10, 22))
    feed.refuses(DUPLICATE, status(52, spent=3000), at(10, 23))
    assert feed.send(status(52, session="two", spent=900), at(10, 24)) == ""
    assert feed.renewed_at() == at(10, 24).isoformat()
    feed.refuses(DUPLICATE, status(52, spent=3000), at(10, 25))


def test_more_api_time_alone_renews_nothing(feed):
    renewed_once(feed)
    feed.refuses(DUPLICATE, status(52, spent=4000, tokens=3000), at(10, 22))
    assert feed.send(status(52, spent=5000), at(10, 24)) == ""
    assert feed.renewed_at() == at(10, 24).isoformat()


def test_token_counts_of_any_earlier_answer_do_not_renew(feed):
    """After a rewind the last answer is an earlier one again, and a helper call then adds API time."""
    renewed_once(feed)
    feed.refuses(DUPLICATE, status(52, spent=4000, tokens=2000), at(10, 22))


def test_a_passed_session_stop_is_not_renewed(feed):
    assert feed.send(status(50, 100, ends=at(11)), at(10, 59)) == ""
    feed.refuses("Stale or inconsistent provider reset time", status(50, 100, ends=at(11)), at(11, 1))


def test_the_display_at_the_end_of_a_window_is_not_a_new_reading(feed):
    assert feed.send(status(50, 100, ends=at(11)), at(10, 59)) == ""
    feed.refuses(DUPLICATE, status(50, None), at(11, 1))
    feed.refuses(DUPLICATE, status(50, None), at(11, 12))
    assert (feed.kept(), feed.renewed_at()) == (samples((at(10, 59), 50)), None)


def test_a_report_that_was_passed_before_renews_nothing(feed):
    feed.harness = "antigravity"
    assert feed.send(usage_report(50, 1.1), at(11, 5)) == ""
    assert feed.send(usage_report(50, 2.2), at(11, 16)) == ""
    assert feed.renewed_at() == at(11, 16).isoformat()
    feed.refuses(DUPLICATE, usage_report(50, 2.2), at(11, 18))
    feed.refuses(DUPLICATE, usage_report(50, 1.1), at(11, 18))
    feed.refuses(DUPLICATE, usage_report(50, 9.9), at(11, 10), run=at(11, 18))
    feed.refuses(STALE_EVENT, usage_report(50, 9.9), at(11, 19), run=at(11, 18))
    # A report that was refused for its time is not remembered: passed with a newer one, it counts.
    assert feed.send(usage_report(50, 9.9), at(11, 18)) == ""
    assert feed.renewed_at() == at(11, 18).isoformat()


def test_a_report_counts_again_once_sixteen_later_ones_were_noted(feed):
    feed.harness = "antigravity"
    for minute in range(17):
        assert feed.send(usage_report(50, minute + 1), at(10, minute)) == ""
        assert len(feed.file()["answers"]) == min(minute + 1, 16)
    assert feed.send(usage_report(50, 1), at(10, 18)) == ""
    assert (feed.renewed_at(), len(feed.file()["answers"])) == (at(10, 18).isoformat(), 16)


def test_an_event_counts_again_once_sixteen_later_ones_were_noted(feed):
    for minute in range(17):
        assert feed.send(status(50, spent=1000 * (minute + 1)), at(10, minute)) == ""
        assert len(feed.file()["answers"]) == min(minute + 1, 16)
    assert 1000 not in [item[1] for item in feed.file()["answers"]]
    assert feed.send(status(52, spent=18000), at(10, 17)) == ""
    assert feed.send(status(54, spent=19000), at(10, 18)) == ""
    assert feed.send(status(50), at(10, 20)) == ""
    assert feed.kept()[-1] == samples((at(10, 20), 50))[0]


def test_other_figures_of_a_session_with_a_lower_api_time_are_accepted(feed):
    renewed_once(feed)
    assert feed.send(status(53, spent=500), at(10, 22)) == ""
    assert feed.kept() == samples((at(10, 10), 52), (at(10, 22), 53))
    assert feed.renewed_at() is None


@pytest.mark.parametrize("harness", ["pi", "antigravity", "claude-code"])
def test_portable_events_with_equal_figures_still_confirm(feed, harness):
    feed.harness = harness
    for minute in (0, 1):
        packet = {"harness": harness, "observed_at": at(10, minute).isoformat(), "windows": [
            {"key": "weekly", "used_percent": "20.25", "resets_at": WEEK_END.isoformat()}]}
        assert feed.send(packet, at(10, minute), "--portable") == ""
    assert feed.read(at(10, 2))[1] is True
    assert set(feed.file()) == {"binding", "mapping", "samples", "fingerprints"}


@pytest.mark.parametrize("harness", ["claude-code", "antigravity"])
def test_the_file_holds_no_session_or_conversation_identifier(feed, harness):
    feed.harness = harness
    session = "0f8c6f7e-2d1a-4c55-9d4e-5b9b4e3c1a20"
    for minute, number in ((5, 1), (6, 2)):
        packet = status(50, session=session, spent=number) if harness == "claude-code" else usage_report(50, number)
        assert feed.send(packet, at(10, minute)) == ""
    assert session not in feed.path.read_text() and "example-conversation" not in feed.path.read_text()


# ------------------------------------------------------------------ generated histories


def history(source: random.Random, harness: str):
    """Answers, calls that only add API time, repeated displays and late events, of one or two sessions."""
    now, sent = at(9, 5), []
    sessions = {"one": [0, 0, None], "two": [0, 0, None]}  # API time, tokens of the last answer, its figures.
    for number in range(14):
        now += timedelta(minutes=source.choice([1, 1, 2, 3, 6, 11]))
        figures = (source.choice([55, 56, 57]), source.choice([10, 11]), source.choice([WEEK_END, WEEK_END, OTHER_END]))
        kind = source.choice(["answer", "answer", "answer", "helper", "repeat", "late"]) if sent else "answer"
        observed = now - timedelta(minutes=source.choice([1, 2, 5])) if kind == "late" else now
        if kind == "repeat":
            packet, shown = source.choice(sent)
        elif harness == "antigravity":
            packet, shown = usage_report(figures[0], number + 0.5, short=figures[1]), figures[:2]
        else:
            name = source.choice(["one", "one", "two"])
            state = sessions[name]
            state[0] += 100
            if kind != "helper" or state[2] is None:
                state[1], state[2] = state[0], figures
            shown = state[2]
            packet = status(shown[0], shown[1], session=name, spent=state[0], tokens=state[1], resets=shown[2])
        sent.append((packet, shown))
        yield now, observed, packet, shown, [earlier for earlier, _ in sent[:-1]]


@pytest.mark.parametrize("harness", ["claude-code", "antigravity"])
def test_histories_keep_the_readings_that_were_kept_without_renewals(feed, harness):
    """Against the rule that keeps a reading for newer events with figures other than the last two kept.

    The two kept readings equal those of that rule without the events that only a remembered mark or a
    renewed time refuses.
    """
    feed.harness = harness
    seen = Counter()
    for seed in range(40):
        feed.path.unlink(missing_ok=True)
        kept = []  # (time, figures) by the rule above.
        for now, observed, packet, shown, earlier in history(random.Random(seed), harness):
            before = feed.file() if feed.path.exists() else {}
            answer = feed.send(packet, observed, run=now)
            taken = shown not in [figures for _, figures in kept] and (not kept or observed > kept[-1][0])
            if taken and answer:
                if answer == DUPLICATE:
                    assert packet in earlier, seed
                    seen["refused as known"] += 1
                else:
                    assert answer == NEWER and kept[-1][0] < observed, seed
                    assert observed.isoformat() <= before["renewed_at"], seed
                    seen["refused as older than a renewal"] += 1
                taken = False
            if taken:
                kept = [*kept[-1:], (observed, shown)]
            after = feed.file()
            assert feed.kept() == samples(*[(moment, figures[0]) for moment, figures in kept]), (seed, answer)
            if before and after["samples"] == before["samples"] and not answer:
                assert after["fingerprints"] == before["fingerprints"] and after["renewed_at"] == observed.isoformat()
                seen["renewed"] += 1
            try:
                latest, confirmed = feed.read(now)
            except Hold:
                continue
            assert not confirmed or len(kept) == 2 and now - kept[0][0] <= timedelta(minutes=10), seed
            assert latest.observed >= kept[-1][0]
    assert seen["renewed"] and seen["refused as known"] and seen["refused as older than a renewal"], seen


# ------------------------------------------------------------------ two processes, and an end at each write


def time_read(feed, moment):
    return feed.read(moment)[0].observed


@pytest.mark.parametrize(("held", "second"), [
    (status(52, spent=4000), status(53, spent=5000)),
    (status(53, spent=5000), status(52, spent=4000)),
], ids=["a renewal, then other figures", "other figures, then a renewal"])
def test_a_second_capture_at_the_same_time_writes_nothing(feed, held, second):
    renewed_once(feed)
    before, moment = feed.content(), at(10, 22)
    with capturing(feed.argv(moment), json.dumps(held).encode(), moment, "hold") as first:
        assert first.message() == HELD
        with capturing(feed.argv(moment), json.dumps(second).encode(), moment) as other:
            code, out, err = other.message()
            assert (code, out, err.strip()) == (2, "", f"HOLD: {BUSY}") and other.exit_code() == 0
        assert feed.content() == before and time_read(feed, moment) == at(10, 20)
        first.release()
        assert first.message() == (0, "", "") and first.exit_code() == 0
    if held["rate_limits"]["seven_day"]["used_percentage"] == 52:
        assert (feed.kept(), feed.renewed_at()) == (samples((at(10, 5), 50), (at(10, 10), 52)), moment.isoformat())
    else:
        assert (feed.kept(), feed.renewed_at()) == (samples((at(10, 10), 52), (moment, 53)), None)


def test_two_first_captures_at_the_same_time_leave_one_reading(feed):
    moment = at(10)
    with capturing(feed.argv(moment), json.dumps(status(50)).encode(), moment, "hold") as first:
        assert first.message() == HELD
        with capturing(feed.argv(moment), json.dumps(status(51, spent=2000)).encode(), moment) as other:
            code, _, err = other.message()
            assert (code, err.strip()) == (2, f"HOLD: {BUSY}") and other.exit_code() == 0
        assert feed.content() is None
        first.release()
        assert first.message() == (0, "", "") and first.exit_code() == 0
    assert feed.kept() == samples((moment, 50))


# Each write of the command: the event that makes it, after a first reading, and the answer to it.
WRITES = {
    "the first reading": (status(50), ""),
    "other figures": (status(52, spent=2000), ""),
    "a renewal": (status(50, spent=2000), ""),
    "the note of a new session": (status(50, session="two", spent=500), DUPLICATE),
}


@pytest.mark.parametrize("moment_of_end", ["before", "after"])
@pytest.mark.parametrize("write", WRITES)
def test_a_process_that_ends_at_a_write_leaves_the_old_or_the_new_file(feed, tmp_path, write, moment_of_end):
    packet, answer = WRITES[write]
    first = write == "the first reading"
    moment = at(10, 5 if first else 8)
    if not first:
        assert feed.send(status(50), at(10, 5)) == ""
    before = feed.content()
    # What an undisturbed capture of this event would leave.
    complete = tmp_path / "complete.json"
    if before:
        complete.write_bytes(before)
    assert feed.send(packet, moment, path=complete) == answer
    with capturing(feed.argv(moment), json.dumps(packet).encode(), moment, moment_of_end) as ended:
        assert ended.message() is None and ended.exit_code() == ENDED
    if moment_of_end == "before":
        assert feed.content() == before
        if first:
            with pytest.raises(Hold, match="Cannot read JSON input"):
                feed.read(moment)
        else:
            assert time_read(feed, moment) == at(10, 5)
        assert feed.send(packet, moment) == answer
        assert feed.content() == complete.read_bytes()
    else:
        assert feed.content() == complete.read_bytes()
        feed.refuses(DUPLICATE, packet, moment)
    assert feed.send(status(58, spent=9000), at(10, 9)) == ""
