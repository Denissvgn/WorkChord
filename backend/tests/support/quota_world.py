"""A subscription of two agents on the real quota service, with the quota check of one of them.

The provider is a stand-in and the clock is simulated. Only the way between the
check and the service is replaced: it can lose a request or its answer.
``run`` calls the check itself. ``command`` runs the command line, here or in a
process of its own, against the real application.
"""

from __future__ import annotations

import asyncio
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
import json
import multiprocessing
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qsl

import httpx
from sqlalchemy import select

from app.cli import iteration_limits
from app.cli.iteration_ci import Hold
from app.cli.iteration_limits import SubscriptionGate
from app.models.agent import AgentActor
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierAccountUpdate,
    SupplierActorLink,
    SupplierCapacityRead,
    SupplierLedgerPage,
    SupplierQuotaMeasurement,
    SupplierResolution,
    SupplierWindowUpdate,
)
from app.services.supplier_capacity_service import SupplierCapacityService
from app.services.supplier_quota_service import SupplierQuotaService
from app.utils.time import as_utc
from tests.support import quota_check_child as child_process
from tests.test_iteration_limits import snapshot
from tests.test_supplier_quota import PM_KEY, _client

MINUTE, HOUR, DAY = timedelta(minutes=1), timedelta(hours=1), timedelta(days=1)
WEEK = 7 * DAY
# Nine in the morning, when the recorded reading was taken. Reports are lost at ten.
START = datetime.fromisoformat("2026-12-07T09:00:00+00:00")
TEN = START + HOUR
STEP = 11 * MINUTE
ORIGIN = "http://127.0.0.1:8001"
NO_ANSWER = "no answer"
READER_ENVIRONMENT = {"QUOTA_WORLD_PM": PM_KEY}


def clock_time(hour: int, minute: int = 0) -> datetime:
    """A time on the first day."""
    return START.replace(hour=hour, minute=minute)


class NoAnswer(Exception):
    pass


class World:
    def __init__(self, factory, scenario, clock, path: Path, monkeypatch):
        self.factory, self.scenario, self.clock, self.path = factory, scenario, clock, path
        self.monkeypatch = monkeypatch
        self.actor, self.peer = scenario.actors[:2]
        self.state = path / "journal.json"
        self.capture_file: Path | None = None
        self.harness, self.instance = "codex", ""
        self.loop = asyncio.get_running_loop()
        self.used, self.stop = 40, None  # What the provider shows.
        self.losing = self.refusing = self.before_post = None
        self.failing = ""  # A part of the path of the reads that fail.
        self.sent: list[dict] = []
        self.requests: list[list] = []
        self.ledger_reads: list[str] = []
        self.lost: list[dict] = []
        self.sent_again = 0
        self.late = False  # A request was handled after its report was set aside.
        self.children: list[Child] = []

    # ------------------------------------------------------------------ the account
    async def open(self, reset: datetime, *, capture=False, windows=("weekly",), recorded=40):
        """The account with a recorded reading of 40 % from nine o'clock."""
        self.reset = reset
        if capture:
            self.harness, self.instance = "claude-code", ORIGIN
            self.capture_file = self.path / "capture.json"
        self.clock.set(START - HOUR)
        self.account = await self.new_account("Subscription", self.actor, self.peer)
        for key in windows[1:]:
            await self.add_window(key)
        self.clock.set(START)
        if recorded is not None:
            await self.report(self.actor, recorded, START, windows=windows)
        return self

    async def new_account(self, name, *actors) -> int:
        async with self.factory() as db:
            service = SupplierQuotaService(db)
            account = await service.create_account(SupplierAccountCreate(
                name=name, provider="provider", harness=self.harness, kind="subscription"))
            for actor in actors:
                await service.link_actor(account["id"], actor, SupplierActorLink())
        return account["id"]

    async def link(self, at, account):
        self.clock.set(at)
        async with self.factory() as db:
            await SupplierQuotaService(db).link_actor(account, self.actor, SupplierActorLink())

    async def add_window(self, key):
        async with self.factory() as db:
            await SupplierQuotaService(db).update_window(self.account, key, SupplierWindowUpdate())

    async def turn(self, state):
        async with self.factory() as db:
            revision = (await db.get(SupplierAccount, self.account)).revision
            await SupplierQuotaService(db).update_account(
                self.account, SupplierAccountUpdate(expected_revision=revision, state=state))

    async def record(self, actor, payload) -> dict:
        """The server handles a report now."""
        async with self.factory() as db:
            return await SupplierQuotaService(db).record_measurement(
                await db.get(AgentActor, actor), SupplierQuotaMeasurement(**payload))

    async def report(self, actor, used, at, *, reset=None, windows=("weekly",), stop=None, handled=None):
        """An agent reports by itself, not through the check."""
        self.clock.set(handled or at)
        payload = {"harness": self.harness, "observed_at": at.isoformat(), "windows": [
            {"key": key, "used_percent": str(used), "resets_at": (reset or self.reset).isoformat()} for key in windows]}
        return await self.record(actor, {**payload, **({"session_limited_until": stop.isoformat()} if stop else {})})

    # ------------------------------------------------------------------ the check
    def _call(self, coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, self.loop).result(60)

    async def capacity(self) -> dict:
        async with self.factory() as db:
            read = await SupplierCapacityService(db).read(actor_id=self.actor)
        return SupplierCapacityRead.model_validate(read).model_dump(mode="json")["agents"][0]

    async def resolved(self) -> dict:
        async with self.factory() as db:
            found = await SupplierQuotaService(db).resolve(actor_id=self.actor)
        return SupplierResolution.model_validate(found).model_dump(mode="json")

    async def _page(self, query) -> dict:
        self.ledger_reads.append(query)
        async with self.factory() as db:
            page = await SupplierQuotaService(db).ledger(self.account, **{k: int(v) for k, v in parse_qsl(query)})
        return SupplierLedgerPage.model_validate(page).model_dump(mode="json")

    async def _post(self, payload, forward):
        """One report of the check on its way to the server."""
        self.sent.append(payload)
        assert "missing" not in self.journal(), "A report without an entry is not sent again"
        if self.losing == "request":
            raise NoAnswer
        if self.before_post:
            await self.before_post()
        reply = await forward()
        if self.losing == "reply":
            raise NoAnswer
        return reply

    def _measure(self, payload):
        try:
            return self._call(self._post(payload, lambda: self.record(self.actor, payload)))
        except NoAnswer:
            raise TimeoutError from None

    def _live(self):
        now = self.clock.now()
        if self.reset <= now:
            self.reset, self.used = self.reset + ((now - self.reset) // WEEK + 1) * WEEK, 3
        limited = self.stop and self.stop > now
        return snapshot(self.used, self.reset, {"windowDurationMins": 300, "usedPercent": 100,
                                                "resetsAt": int(self.stop.timestamp())} if limited else None)

    def event(self, at, used=None, *, windows=("weekly",), reset=None, stop=None, account=None, single=False):
        """The capture file after a status event, or after two that agree."""
        self.used = self.used if used is None else used
        samples = [{"harness": self.harness, "observed_at": time.isoformat(), "windows": [
            {"key": key, "used_percent": f"{self.used}.000000", "resets_at": (reset or self.reset).isoformat()}
            for key in windows], **({"session_limited_until": stop.isoformat()} if stop else {})}
            for time in ([at] if single else [at - MINUTE, at])]
        self.capture_file.write_text(json.dumps({
            "binding": {"account": account or self.account, "actor": self.actor, "harness": self.harness,
                        "instance": self.instance},
            "mapping": {key: key for key in windows}, "samples": samples,
            "fingerprints": [sample["observed_at"] for sample in samples]}))

    async def run(self, at, *, report=True, boundary=False, state=None):
        """The result of the check, or why it holds."""
        self.clock.set(at)
        gate = SubscriptionGate(
            self.actor, self.account, state or self.state, capacity=lambda: self._call(self.capacity()),
            resolve=lambda: self._call(self.resolved()), measure=self._measure, read=self._live, clock=self.clock.now,
            ledger=lambda: iteration_limits.read_ledger(lambda query: self._call(self._page(query)), gate.since),
            harness=self.harness, readings=self.capture_file, instance=self.instance)
        try:
            return await asyncio.to_thread(gate.check, report=report, boundary=boundary)
        except Hold as hold:
            return str(hold)
        except TimeoutError:
            return NO_ANSWER

    async def runs(self, first, count, **options) -> list:
        return [await self.run(first + number * STEP, **options) for number in range(count)]

    async def lose(self, how, at=TEN, *, used=50, **event) -> dict:
        """A changed figure is reported, and the request or only its answer is lost."""
        self.used = used
        if self.capture_file:
            self.event(at, **event)
        self.losing = how
        first = await self.run(at)
        self.losing = None
        assert first == NO_ANSWER, first
        self.lost.append(self.journal()["pending"])
        return self.lost[-1]

    # ------------------------------------------------------------------ the command line
    def argv(self, *options, account=None, state=None) -> list[str]:
        profile = self.path / "profile.toml"
        if not profile.exists():
            profile.write_text(f'base_url = "{ORIGIN}"\n[secret_refs]\n'
                               'worker = "QUOTA_WORLD_WORKER"\npm = "QUOTA_WORLD_PM"\n')
        return ["quota-check", "--instance-profile", str(profile), "--actor-id", str(self.actor),
                "--account-id", str(account or self.account), "--secret-ref", "worker", "--reader-ref", "pm",
                "--state", str(state or self.state), "--readings", str(self.capture_file), *options]

    @property
    def environment(self):
        return {**READER_ENVIRONMENT, "QUOTA_WORLD_WORKER": self.scenario.actor_keys[0]}

    async def handle(self, method, path, key, content) -> tuple:
        """Answer a request of the command: status and body, or nothing."""
        body = json.loads(content) if content else None
        self.requests.append([method, path, body])

        async def forward():
            async with _client() as client:
                response = await client.request(method, path, headers={"X-Agent-API-Key": key}, json=body)
            return response.status_code, response.json()

        if self.failing and self.failing in path:
            return 503, {"detail": "Unavailable"}
        if method == "GET":
            return await forward()
        try:
            return await self._post(body, self._refuse if self.refusing else forward)
        except NoAnswer:
            return None, None

    async def _refuse(self):
        return self.refusing, {"detail": "Refused"}

    async def command(self, at, *options, **target) -> SimpleNamespace:
        self.clock.set(at)
        real = child_process._client

        def respond(request):
            return child_process.answer(request, self._call(self.handle(
                request.method, request.url.raw_path.decode(), request.headers["x-agent-api-key"], request.content)))

        with self.monkeypatch.context() as patch:
            patch.setattr(httpx, "Client", lambda **kwargs: real(transport=httpx.MockTransport(respond), **kwargs))
            patch.setattr(iteration_limits, "datetime", child_process.at_time(self.clock.now))
            for name, value in self.environment.items():
                patch.setenv(name, value)
            code, out, err = await asyncio.to_thread(child_process.printed, self.argv(*options, **target))
        return SimpleNamespace(code=code, out=out, err=err)

    def child(self) -> Child:
        self.children.append(Child(self))
        return self.children[-1]

    # ------------------------------------------------------------------ what is left
    def journal(self, state=None) -> dict:
        return json.loads((state or self.state).read_text())

    async def entries(self, report, account=None) -> list[tuple[str, str]]:
        """What the ledger holds of a report: windows, and whether they counted."""
        return sorted((entry.details["window_key"], "superseded" if entry.details.get("superseded") else "counted")
                      for entry in await self._observations(account or self.account)
                      if entry.actor_id == self.actor and _same_time(entry, report) and _same_figures(entry, report))

    async def _observations(self, account):
        async with self.factory() as db:
            return (await db.scalars(select(SupplierQuotaLedgerEntry).where(
                SupplierQuotaLedgerEntry.account_id == account, SupplierQuotaLedgerEntry.kind == "observation")
                .order_by(SupplierQuotaLedgerEntry.id))).all()

    async def check_books(self):
        """No report has two entries, none with an entry is set aside, and the newest counted reading is recorded."""
        async with self.factory() as db:
            accounts = (await db.scalars(select(SupplierAccount.id))).all()
        journals = [path for path in self.path.glob("**/*.json") if path != self.capture_file]
        kept = [item for path in journals for item in self.journal(path).get("set_aside", [])]
        for report in self.sent:
            found = [entry for account in accounts for entry in await self._observations(account)
                     if entry.actor_id == self.actor and _same_time(entry, report)]
            assert max(Counter(entry.details["window_key"] for entry in found).values(), default=0) <= 1
            for item in kept:
                if item["report"] == report and not self.late:
                    assert all(as_utc(entry.created_at) > _time(item["set_aside_at"])
                               for entry in found if _same_figures(entry, report))
        for account in accounts:
            await self._check_recorded(account)
        for report in self.lost:
            assert sum(sent == report for sent in self.sent) == 1 + self.sent_again * (report is self.lost[0])

    async def _check_recorded(self, account):
        counted = [entry for entry in await self._observations(account) if not entry.details.get("superseded")]
        async with self.factory() as db:
            for window in (await db.scalars(select(SupplierQuotaWindow).where(
                    SupplierQuotaWindow.account_id == account))).all():
                state = await db.scalar(select(SupplierQuotaWindowState).where(
                    SupplierQuotaWindowState.window_id == window.id).order_by(
                    SupplierQuotaWindowState.starts_at.desc()).limit(1))
                own = [entry for entry in counted if entry.details["window_key"] == window.key]
                if own and state.last_source == "measured":
                    newest = max(own, key=lambda entry: (_time(entry.details["observed_at"]), entry.id))
                    assert (state.used, as_utc(state.last_observed_at)) == (
                        Decimal(newest.details["used_percent"]), _time(newest.details["observed_at"]))


def _time(value: str) -> datetime:
    return as_utc(datetime.fromisoformat(value))


def _same_time(entry, report) -> bool:
    return _time(entry.details["observed_at"]) == _time(report["observed_at"])


def _same_figures(entry, report) -> bool:
    return any(entry.details["window_key"] == window["key"]
               and Decimal(entry.details["used_percent"]) == Decimal(window["used_percent"])
               and _time(entry.details["resets_at"]) == _time(window["resets_at"]) for window in report["windows"])


class Child:
    """The command in a process of its own."""

    def __init__(self, world: World):
        context = multiprocessing.get_context("spawn")
        self.world = world
        self.connection, theirs = context.Pipe()
        self.process = context.Process(target=child_process.serve, args=(theirs,), daemon=True)
        self.process.start()
        theirs.close()

    def _next(self):
        assert self.connection.poll(120), "The check in the other process does not answer"
        try:
            return self.connection.recv()
        except EOFError:
            return None

    async def command(self, at, *options, end=None, during=None):
        """The result of one check, or nothing when the process ended. ``during`` is awaited before each answer."""
        world = self.world
        world.clock.set(at)
        self.connection.send({"argv": world.argv(*options), "now": at, "environment": world.environment, "end": end})
        while (message := await asyncio.to_thread(self._next)) is not None:
            kind, *rest = message
            if kind == "result":
                return SimpleNamespace(**dict(zip(("code", "out", "err"), rest, strict=True)))
            if during:
                await during(*rest[:2])
            self.connection.send(await world.handle(*rest))
        self.process.join(60)
        assert self.process.exitcode == child_process.ENDED
        return None

    def close(self):
        if self.process.is_alive():
            self.connection.send(None)
            self.process.join(60)
        self.connection.close()
