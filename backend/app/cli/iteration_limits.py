"""Reconcile subscription measurements before a new decision or after an attempt.

The host binds a single actor to its own harness and serializes by supplier account.
These checks never authorize a dispatch, a paid API allocation or a claim renewal.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from threading import Timer
from typing import Callable, Iterable, Iterator

from app.cli.iteration_ci import Hold, load_json, write_json_atomic
from app.services.supplier_quota_service import (
    CLOCK_SKEW,
    NEWER_READING_RECORDED,
    POSSIBLE_SESSION_WINDOW,
    SUPERSEDED_REASONS,
    reading_effect,
)

# The server can still finish a request that this command gave up. A report without an entry waits this long.
LATE_ARRIVAL = timedelta(minutes=10)
# The server's answer to a reading taken before the actor's present assignment. It never records that one.
BEFORE_ASSIGNMENT = "supplier_measurement_before_assignment"


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def instant(value: str) -> datetime:
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise Hold("Quota time zone missing")
    return stamp.astimezone(timezone.utc)


def read_codex() -> dict:
    """One bounded, read-only exchange. Do not pass WorkChord secrets to the harness."""
    messages = [
        {"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "workchord", "version": "1"}}},
        {"method": "initialized"},
        {"id": 2, "method": "account/rateLimits/read", "params": None},
    ]
    allowed = {"PATH", "HOME", "USER", "TMPDIR", "LANG", "CODEX_HOME", "XDG_CONFIG_HOME"}
    with subprocess.Popen(
        ["codex", "app-server", "--listen", "stdio://"],
        env={k: v for k, v in os.environ.items() if k in allowed},
        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ) as process:
        timeout = Timer(30, process.kill)
        timeout.start()
        try:
            for message in messages:
                print(json.dumps(message), file=process.stdin, flush=True)
                if "id" not in message:
                    continue
                for line in process.stdout:
                    packet = json.loads(line)
                    if packet.get("id") != message["id"]:
                        continue
                    if not isinstance(packet.get("result"), dict):
                        raise Hold("Codex refused the rate-limit read")
                    if message["id"] == 2:
                        return packet["result"]
                    break
                else:
                    raise Hold("No Codex rate-limit observation")
        finally:
            timeout.cancel()
            process.kill()
    raise Hold("No Codex rate-limit observation")


@dataclass(frozen=True)
class Sample:
    observed: datetime
    windows: dict[str, tuple[int | str, datetime]]
    short_stop: datetime | None
    harness: str = "codex"

    def payload(self) -> dict:
        data = {"harness": self.harness, "observed_at": self.observed.isoformat(), "windows": [
            {"key": key, "used_percent": used, "resets_at": end.isoformat()}
            for key, (used, end) in sorted(self.windows.items())
        ]}
        if self.short_stop:
            data["session_limited_until"] = self.short_stop.isoformat()
        return data


def sample(snapshot: dict, observed: datetime, buckets: dict[str, str]) -> Sample:
    """Match provider identifiers to explicit window keys, never by list position."""
    default = snapshot["rateLimits"]
    indexed = dict(snapshot.get("rateLimitsByLimitId") or {})
    key = default.get("limitId") or "codex"
    if key in indexed and any(indexed[key].get(k) != default.get(k) for k in ("primary", "secondary")):
        raise Hold("Conflicting default and named quota readings")
    indexed[key] = default
    windows = {}
    stopped = []
    for name, meter in indexed.items():
        if (meter.get("limitId") or name) != name or name not in buckets:
            raise Hold("Unmapped supplier bucket")
        exhausted = False
        for field in ("primary", "secondary"):
            value = meter.get(field)
            if value is None:
                continue
            minutes, used, stamp = (value.get(k) for k in ("windowDurationMins", "usedPercent", "resetsAt"))
            if (type(minutes) is not int or not 0 < minutes <= 10080 or type(stamp) is not int
                    or type(used) is not int or not 0 <= used <= 100):
                raise Hold("Malformed quota reading")
            end = datetime.fromtimestamp(stamp, timezone.utc)
            if not observed < end <= observed + timedelta(minutes=minutes, seconds=60):
                raise Hold("Stale or inconsistent reset time")
            exhausted |= used == 100
            if minutes == 10080:
                if buckets[name] in windows:
                    raise Hold("Duplicate weekly window")
                windows[buckets[name]] = (used, end)
            elif used == 100:
                # A session stop belongs to this actor and cannot replenish a weekly window.
                stopped.append(end)
        if meter.get("rateLimitReachedType") and not exhausted:
            raise Hold("Supplier refused work without a matching exhausted window")
    if set(windows) != set(buckets.values()) or "weekly" not in windows:
        raise Hold("Incomplete weekly coverage")
    return Sample(observed, windows, max(stopped, default=None))


def _account(view: dict, actor: int, account: int) -> dict:
    if (view.get("account_id") != account or view.get("actor_id") != actor
            or view.get("account_kind") != "subscription" or view.get("quota_unit") != "percent"):
        raise Hold("Supplier or actor changed")
    result = {w["key"]: w for w in view["windows"]}
    if not result and view.get("reason") == "window_not_applicable":
        raise Hold("Check window applicability for the chosen model")
    if not result or len(result) != len(view["windows"]) or any(Decimal(w["limit"]) != 100 for w in result.values()):
        raise Hold("Check supplier window definitions")
    return result


def _effect(row: dict, observed: datetime, used, end: datetime) -> str:
    """What the server would do with this newer reading of one window, by the server's own rule."""
    if not row.get("resets_at") or row.get("used") is None:
        return "apply"
    return reading_effect(instant(row["resets_at"]), Decimal(row["used"]), observed, end, Decimal(used))


def _check_order(rows: dict, reading: Sample) -> tuple[bool, bool]:
    """Whether the reading changes a reset, and whether a second live reading must agree before it is recorded.

    Lower use needs that second reading too: the server takes the lower figure as it is.
    """
    rollover = confirm = False
    for name, (used, end) in reading.windows.items():
        row = rows[name]
        if row.get("observed_at") and instant(row["observed_at"]) > reading.observed:
            raise Hold("Newer supplier observation")
        effect = _effect(row, reading.observed, used, end)
        if effect == "superseded":
            raise Hold(f"WorkChord would not count this reading of {name} ({POSSIBLE_SESSION_WINDOW}). It shows less "
                       f"use than recorded, and its reset {end.isoformat()} is not the recorded {row['resets_at']} but "
                       "close enough for a session window. Check that it is the weekly window. If it is, check again "
                       "after its reset, or have an admin record the usage with the correct resets_at")
        moved = row.get("reset_pending") or not row.get("resets_at") or instant(row["resets_at"]) != end
        rollover |= bool(moved and effect == "apply")
        confirm |= not row.get("reset_pending") and row.get("used") is not None and Decimal(used) < Decimal(row["used"])
    return rollover, rollover or confirm


def _figures(used, observed, end, open_work, limit) -> dict:
    remaining = None if used is None else str(limit - Decimal(used) - open_work)
    return {"used": None if used is None else str(used), "remaining": remaining,
            "observed_at": observed, "resets_at": end}


def compare(rows: dict, reading: Sample) -> dict:
    """The recorded figures beside the provider's newer ones, per window. It writes nothing.

    Both remainders leave out what WorkChord keeps open for running work, so they compare like for like.
    """
    windows = []
    for name, (used, end) in sorted(reading.windows.items()):
        row = rows[name]
        open_work = sum((Decimal(row.get(k) or 0) for k in ("estimated", "reserved")), Decimal(0))
        limit = Decimal(row["limit"])
        # The time of an unobserved reset is no observation.
        recorded = row.get("observed_at") if row.get("source") != "window_reset" else None
        if not recorded:
            state = "unavailable"
        elif (instant(recorded) > reading.observed
              or _effect(row, reading.observed, used, end) == "superseded"):
            state = "superseded"
        elif _matches({name: row}, Sample(reading.observed, {name: (used, end)}, None)):
            state = "synchronized"
        else:
            state = "unsynchronized"
        windows.append({"key": name, "state": state,
                        "recorded": _figures(row.get("used"), recorded, row.get("resets_at"), open_work, limit),
                        "observed": _figures(used, reading.observed.isoformat(), end.isoformat(), open_work, limit)})
    return {"synchronized": all(w["state"] == "synchronized" for w in windows), "windows": windows}


def _matches(rows: dict, reading: Sample) -> bool:
    """Whether the server already holds this reading, also where it kept its own reset."""
    return all(
        rows[k].get("source") == "measured" and not rows[k]["stale"] and not rows[k]["reset_pending"]
        and rows[k].get("observed_at") and rows[k].get("used") is not None
        and Decimal(rows[k]["used"]) == Decimal(used)
        and (instant(rows[k]["resets_at"]) == end or _effect(rows[k], reading.observed, used, end) == "keep_reset")
        for k, (used, end) in reading.windows.items()
    )


def read_ledger(page: Callable[[str], dict], since: datetime) -> Iterator[dict]:
    """The ledger, newest first. A page that was read is given whole, and the next one is read only while
    it can hold an entry made since then."""
    current = page("limit=100")
    yield from current["items"]
    while current.get("has_more") and instant(current["items"][-1]["created_at"]) >= since:
        current = page(f"limit=200&before_id={current['next_before_id']}")
        yield from current["items"]


def _check_records(saved: dict) -> None:
    """Hold when the journal's own records of reports without an entry cannot be read."""
    try:
        aside = saved.get("set_aside", [])
        looks = [saved["missing"]] if "missing" in saved else []
        for item in aside:
            for time in (item["report"]["observed_at"], item["missing_since"], item["set_aside_at"]):
                instant(time)
        for item in looks:
            instant(item["since"])
        sound = isinstance(aside, list) and all(
            isinstance(item["reasons"], list) and all(isinstance(reason, str) for reason in item["reasons"])
            for item in (*aside, *looks))
    except (Hold, KeyError, TypeError, ValueError, AttributeError):
        sound = False
    if not sound:
        raise Hold("Invalid record of a missing quota report in the journal (missing or set_aside)")


@dataclass
class SubscriptionGate:
    """Callbacks use the authenticated actor. Keep one protected journal per actor and account."""
    actor: int
    account: int
    state: Path
    capacity: Callable[[], dict]
    resolve: Callable[[], dict]
    measure: Callable[[dict], dict]
    read: Callable[[], dict] = read_codex
    clock: Callable[[], datetime] = now_utc
    ledger: Callable[[], Iterable[dict]] | None = None
    harness: str = "codex"
    readings: Path | None = None
    instance: str = ""
    # The last reading beside the recorded one, kept for the operator when the check holds.
    comparison: dict | None = field(default=None, init=False)
    # The ledger has no entry of the pending report from before this time.
    since: datetime | None = field(default=None, init=False)
    # The reports set aside so far. Each later journal keeps them.
    set_aside: list = field(default_factory=list, init=False)

    def check(self, *, report: bool, boundary: bool = False, buckets: dict[str, str] | None = None) -> dict:
        """A changed input invalidates prior decisions even after successful reconciliation."""
        from app.cli.iteration_publish import _journal_lock

        with _journal_lock(self.state.parent / f"supplier-{self.account}"):
            return self._check(report, boundary, buckets)

    def _check(self, report, boundary, buckets):
        self.comparison = None
        binding = {"actor": self.actor, "account": self.account, "harness": self.harness, "instance": self.instance}
        if self.readings is None and self.harness != "codex":
            raise Hold("Waiting for a fresh subscription status event")
        if self.readings is not None and self.state.resolve() == self.readings.resolve():
            raise Hold("Use separate observation and recovery journals")
        saved = load_json(self.state) if self.state.exists() else {}
        if saved and saved.get("binding") != binding:
            raise Hold("Different quota journal owner")
        _check_records(saved)
        self.set_aside = saved.get("set_aside", [])
        if saved.get("wake_at") and not boundary and instant(saved["wake_at"]) > self.clock():
            raise Hold(f"Supplier paused until {saved['wake_at']}")
        info = self.resolve()
        if info.get("harness", self.harness) != self.harness:
            raise Hold("Subscription harness changed")
        if info.get("actor_id") != self.actor or info.get("account_id") != self.account or info.get("status") != "set":
            raise Hold("Supplier binding unavailable")
        until = info.get("session_limited_until")
        active_stop = instant(until) if until and instant(until) > self.clock() else None
        if active_stop and not boundary and not saved.get("pending"):
            raise Hold(f"Session paused until {instant(until).isoformat()}")
        current = self.capacity()
        rows = _account(current, self.actor, self.account)
        if self.readings is None:
            buckets = buckets or {"codex": "weekly"}
        if buckets is not None and (set(rows) != set(buckets.values()) or len(rows) != len(buckets)):
            raise Hold("Check coverage of supplier limits")
        pending = saved.get("pending")
        if pending:
            if pending.get("harness") != self.harness:
                raise Hold("Pending subscription profile changed")
            if any(k not in {"windows", "observed_at", "session_limited_until", "harness"} for k in pending):
                raise Hold("Invalid pending quota report")
            # The last POST may have landed. Never invent a replacement time for a retry.
            observed = instant(pending["observed_at"])
            if not report:
                raise Hold("Reconcile pending supplier measurement")
            captured_stop = pending.get("session_limited_until")
            preserves_stop = not active_stop or (captured_stop and instant(captured_stop) >= active_stop)
            earlier = saved.get("missing", {}).get("reasons", ())
            reasons = {*earlier, *self._not_sent_again(pending, observed, rows)}
            if not reasons and preserves_stop:
                if self._send(pending, final=BEFORE_ASSIGNMENT) == BEFORE_ASSIGNMENT:
                    reasons.add(BEFORE_ASSIGNMENT)
                rows = _account(self.capacity(), self.actor, self.account)
            found = self._entries(pending, observed)
            for window in pending["windows"]:
                details = found.get(window["key"])
                if details is None:
                    self._no_entry(saved, observed, sorted(reasons))
                elif details.get("superseded"):
                    self._not_counted(details.get("superseded_reason"))
            session = pending.get("session_limited_until")
            if session and instant(session) > self.clock():
                hold = self.resolve().get("session_limited_until")
                if not hold or instant(hold) < instant(session):
                    raise Hold("Unconfirmed session hold")
            self._save({"binding": binding})
            raise Hold("Measurement reconciled. Refresh the work decision")

        if self.readings is not None:
            from app.cli.subscription_sources import captured_reader
            reading, confirmed = captured_reader(self.readings, self.actor, self.account, self.harness, instance=self.instance, clock=self.clock)
            if set(rows) != set(reading.windows):
                raise Hold("Check model-specific subscription coverage")
        else:
            reading = sample(self.read(), self.clock(), buckets)
            confirmed = False
        if saved.get("wake_at") and reading.observed < instant(saved["wake_at"]) <= self.clock():
            raise Hold("Waiting for a reading after the session limit")
        self.comparison = compare(rows, reading)
        rollover, confirm = _check_order(rows, reading)
        if confirm and self.readings is not None and not confirmed:
            raise Hold("Confirm the new window or the lower usage with a second fresh status event")
        if confirm and self.readings is None:
            again = sample(self.read(), self.clock(), buckets)
            if (reading.short_stop != again.short_stop or any(
                    end != again.windows[k][1] or used > again.windows[k][0]
                    for k, (used, end) in reading.windows.items())):
                raise Hold("Inconsistent reset evidence")
            reading = again
        if self.readings and boundary and any(row.get("observed_at") and
                                              instant(row["observed_at"]) >= reading.observed
                                              for row in rows.values()):
            raise Hold("Waiting for a new attempt boundary measurement")
        # After a reset or a session limit WorkChord waits for a report, also when the figure stayed the same.
        awaited = (current.get("observation") or {}).get("state") == "reset"
        changed = boundary or rollover or bool(reading.short_stop) or awaited or not _matches(rows, reading)
        if changed:
            if not report:
                raise Hold("Refresh usage before dispatch")
            if self.resolve() != info or _account(self.capacity(), self.actor, self.account) != rows:
                raise Hold("Concurrent supplier change")
            payload = reading.payload()
            if active_stop:
                # A boundary report must not erase a short limit that still applies.
                payload["session_limited_until"] = max(active_stop, reading.short_stop or active_stop).isoformat()
            self._save({"binding": binding, "pending": payload})
            self._send(payload)
            current = self.capacity()
            rows = _account(current, self.actor, self.account)
            if not _matches(rows, reading) or not all(
                    instant(row["observed_at"]) == reading.observed for row in rows.values()):
                raise Hold("Measurement changed before readback")
        deadlines = [end for used, end in reading.windows.values() if Decimal(used) == 100]
        if reading.short_stop:
            deadlines.append(reading.short_stop)
        if active_stop:
            deadlines.append(active_stop)
        result = {"binding": binding, "observed_at": reading.observed.isoformat(),
                  "refresh_decision": changed, "rollover": rollover,
                  "wake_at": max(deadlines).isoformat() if deadlines else None}
        if report:
            self._save(result)
        if deadlines:
            raise Hold(f"Supplier limit reached. Recheck at {result['wake_at']}")
        for row in rows.values():
            remaining = Decimal(row["limit"]) - sum(Decimal(row[k]) for k in ("used", "estimated", "reserved"))
            if remaining <= 0 or remaining != Decimal(row["remaining"]):
                raise Hold("No verified headroom")
        seen = current.get("observation") or {}
        if seen.get("state") == "exhausted":
            # The server keeps the hold of a used-up week that the supplier reset early.
            raise Hold(f"WorkChord hands out no work before {seen.get('expires_at')}: {seen.get('reason')}")
        return {**result, "windows": rows}

    def _save(self, journal):
        write_json_atomic(self.state, {**journal, **({"set_aside": self.set_aside} if self.set_aside else {})})

    def _not_sent_again(self, pending, observed, rows) -> set[str]:
        """Why this report is over for the command, whether or not it arrived."""
        reasons = set()
        if {w["key"] for w in pending["windows"]} != set(rows):
            reasons.add("windows_changed")
        if any(instant(w["resets_at"]) <= self.clock() for w in pending["windows"]):
            reasons.add("window_ended")
        for row in rows.values():
            if row.get("observed_at") and instant(row["observed_at"]) >= observed:
                # The time of an unobserved reset is no reading.
                reasons.add("window_ended" if row.get("source") == "window_reset" else NEWER_READING_RECORDED)
        return reasons

    def _entries(self, pending, observed) -> dict[str, dict]:
        """What the ledger says about this report, by window."""
        # The server refuses a reading that is further ahead of its clock.
        self.since = observed - CLOCK_SKEW
        found = {}
        for entry in self.ledger() if self.ledger else ():
            for window in pending["windows"]:
                if window["key"] not in found and self._confirmed(entry, observed, window):
                    found[window["key"]] = entry["details"]
            if len(found) == len(pending["windows"]):
                break
        return found

    def _no_entry(self, saved, observed, reasons):
        """Set a report without an entry aside, once it is not sent again and had time to arrive."""
        if not reasons or not self.ledger:
            raise Hold("Unconfirmed actor measurement. Reconcile the supplier ledger")
        now, why = self.clock(), ", ".join(reasons)
        missing = saved.get("missing")
        if not missing:
            missing = {"since": now.isoformat(), "reasons": reasons}
            self._save({"binding": saved["binding"], "pending": saved["pending"], "missing": missing})
        due = instant(missing["since"]) + LATE_ARRIVAL
        if now < due:
            raise Hold("Unconfirmed actor measurement. WorkChord has no entry of the report from "
                       f"{observed.isoformat()}, which is not sent again ({why}). A check with --report at "
                       f"{due.isoformat()} or later sets it aside if there is still no entry")
        # One write: the journal holds the report either as pending or in the list.
        self.set_aside = [*self.set_aside, {"report": saved["pending"], "reasons": reasons,
                                            "missing_since": missing["since"], "set_aside_at": now.isoformat()}]
        self._save({"binding": saved["binding"]})
        raise Hold(f"The report from {observed.isoformat()} is set aside: WorkChord has no entry of it ({why}). The "
                   "journal keeps it. Run the check with --report again for a new reading (a capture file needs a new "
                   "status event first)")

    def _confirmed(self, entry, observed, window):
        details = entry.get("details") or {}
        return (entry.get("actor_id") == self.actor and entry.get("account_id") == self.account
                and entry.get("window_key") == window["key"] and entry.get("kind") == "observation"
                and details.get("observed_at")
                and instant(details["observed_at"]) == observed
                and Decimal(details["used_percent"]) == Decimal(window["used_percent"])
                and instant(details["resets_at"]) == instant(window["resets_at"]))

    def _send(self, payload, final=None):
        """Send the report. The refusal named as final is returned; every other one holds."""
        receipt = self.measure(payload)
        if final and receipt.get("actor_id") == self.actor and receipt.get("reason") == final:
            return final
        if receipt.get("actor_id") != self.actor or not receipt.get("quota_recorded"):
            if receipt.get("actor_id") == self.actor and receipt.get("reason") in SUPERSEDED_REASONS:
                self._not_counted(receipt["reason"])
            raise Hold("Measurement refused")

    def _not_counted(self, reason):
        """The server kept the reading only for the record. Nothing is pending any more: the next check reads again."""
        self._save({"binding": load_json(self.state)["binding"]})
        raise Hold(f"WorkChord kept the reading only for the record ({reason}). Take a new reading")


@dataclass(frozen=True)
class RunCheckpoint:
    """Reference existing protected execution evidence without copying its credentials."""
    actor: int
    task: int
    assignment: int
    run: int
    generation: int
    version: int
    brief_revision: int
    head: str

    def save(self, path: Path, gate: SubscriptionGate, *, operation: str) -> None:
        if operation not in {"work", "verify", "publish", "submit"} or self.actor != gate.actor:
            raise Hold("Check interrupted operation and actor")
        data = {"execution": asdict(self), "account": gate.account, "operation": operation}
        if path.exists() and load_json(path) != data:
            raise Hold("An earlier checkpoint requires reconciliation")
        write_json_atomic(path, data)

    def resume(self, path: Path, gate: SubscriptionGate, decision: Callable[[], dict]) -> str:
        """Return the next readback step. A wake or elapsed lease never authorizes a write."""
        saved = load_json(path)
        if (saved.get("execution") != asdict(self) or gate.actor != self.actor
                or saved.get("account") != gate.account):
            raise Hold("Reconcile the saved execution and candidate")
        # A successful submit consumes the claim. Inspect exact delivery receipts first,
        # including after a lost reply. Never issue the external operation from this step.
        if saved["operation"] in {"publish", "submit"}:
            return "reconcile_delivery"
        if saved["operation"] not in {"work", "verify"}:
            raise Hold("Unknown checkpoint operation")
        queue = decision()
        item = queue.get("current") or {}
        task, assignment, run, claim = (item.get(k) or {} for k in ("task", "assignment", "run", "claim"))
        if (queue.get("state") != "resume" or item.get("blocker_codes")
                or (queue.get("actor") or {}).get("id") != self.actor
                or task.get("id") != self.task or task.get("version") != self.version
                or task.get("brief_revision") != self.brief_revision or task.get("status") != "active"
                or assignment.get("id") != self.assignment or assignment.get("actor_id") != self.actor
                or assignment.get("state") != "accepted" or run.get("id") != self.run
                or run.get("actor_id") != self.actor or run.get("assignment_id") != self.assignment
                or run.get("task_id") != self.task or run.get("status") != "running"
                or claim.get("claim_generation") != self.generation
                or instant(claim["claim_expires_at"]) <= max(gate.clock(), instant(queue["server_time"]))):
            raise Hold("PM recovery required for the saved assignment")
        gate.check(report=True)
        return "resume_work"


def add_arguments(commands) -> None:
    command = commands.add_parser("quota-check", help="Check the linked subscription from read-only observations")
    command.add_argument("--instance-profile", required=True, type=Path)
    command.add_argument("--actor-id", required=True, type=int)
    command.add_argument("--account-id", required=True, type=int)
    command.add_argument("--secret-ref", required=True, help="Reporting agent credential reference")
    command.add_argument("--reader-ref", required=True, help="PM credential reference for the capacity read")
    command.add_argument("--state", required=True, type=Path, help="Private observation journal for this actor")
    command.add_argument("--readings", type=Path, help="Local quota-capture file for this profile")
    command.add_argument("--report", action="store_true", help="Reconcile a verified change through the agent API")
    command.add_argument("--boundary", action="store_true", help="Send a start or end measurement even if unchanged")


def quota_check(args) -> int:
    import httpx

    from app.cli.iteration_profiles import _read, _service_origin
    from app.cli.iteration_publish import WorkChordClient

    profile = _read(args.instance_profile.resolve())
    origin = profile["base_url"]
    if not _service_origin(origin) or min(args.actor_id, args.account_id) <= 0 or args.boundary and not args.report:
        raise Hold("Check the instance origin, actor, account and reporting mode")

    def secret(ref):
        if ref == (profile.get("dispatch") or {}).get("reader_secret_ref"):
            raise Hold("Only agent references can be used for quota checks")
        value = os.environ.get(profile["secret_refs"][ref])
        if not value:
            raise Hold("Agent credentials unavailable")
        return value

    with httpx.Client(timeout=20) as agent_client, httpx.Client(timeout=20) as reader_client:
        agent = WorkChordClient(origin, secret(args.secret_ref), client=agent_client)
        pm = WorkChordClient(origin, secret(args.reader_ref), client=reader_client)
        if (agent.get("/agent/capabilities")["actor"]["id"] != args.actor_id
                or pm.get("/agent/capabilities")["actor"]["role"] != "pm"):
            raise Hold("Check actor identity and planning reader")

        account = pm.get(f"/supplier-accounts/{args.account_id}")
        if (account.get("id") != args.account_id or account.get("kind") != "subscription"
                or account.get("state") != "active" or not account.get("harness")):
            raise Hold("A linked subscription with a known harness is required")
        harness = account["harness"]

        def measure(payload):
            response = agent_client.post(agent.origin + "/agent/supplier-quota/measurements", json=payload)
            response.raise_for_status()
            return response.json()

        def capacity():
            row, = pm.get(f"/supplier-capacity?actor_id={args.actor_id}")["agents"]
            return row

        def resolve():
            current = pm.get(f"/supplier-accounts/{args.account_id}")
            if current.get("state") != "active" or current.get("kind") != "subscription":
                raise Hold("Inactive subscription")
            return {**pm.get(f"/supplier-accounts/resolve?actor_id={args.actor_id}"),
                    "harness": current["harness"]}

        def ledger_page(query):
            return pm.get(f"/supplier-accounts/{args.account_id}/ledger?{query}")

        gate = SubscriptionGate(args.actor_id, args.account_id, args.state, capacity, resolve, measure,
                                ledger=lambda: read_ledger(ledger_page, gate.since),
                                harness=harness, readings=args.readings, instance=origin.rstrip("/"))
        try:
            result = gate.check(report=args.report, boundary=args.boundary)
        except Hold:
            if gate.comparison:
                print(json.dumps({"comparison": gate.comparison}, sort_keys=True))
            raise
        print(json.dumps({**result, "comparison": gate.comparison}, sort_keys=True))
    return 0
