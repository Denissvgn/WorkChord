"""What one ``wait`` remembers between reads and between calls.

One file holds the last reported value of each watch, how its reads went, and the cooldown of each
service. It holds no amounts, headers, response bodies or credentials.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from app.cli.iteration_ci import Hold, load_json, write_json_atomic
from app.cli.iteration_throttle import ReadThrottle, cooldown


STATE_VERSION = 2
READ_BUDGET = 4
SERVICES = {"task": "workchord", "iteration": "workchord", "quota": "workchord", "pr": "github"}
NEXT_STEPS = {
    "stopped": "Check the rate limit of the service, then add --retry {watch} to one wait call with the same watches",
    "unreachable": "Check the watch, its credential and the connection of this host",
}


def service_of(watch: str) -> str | None:
    """The service that a watch reads, or None for a process or file of this host."""
    return SERVICES.get(watch.partition(":")[0])


def _stored_state(path: Path) -> dict:
    """Read a stored state, and refuse a file that is not one: it is never overwritten."""
    if not path.exists():
        return {}
    stored = load_json(path)
    version = stored.get("version", 1)
    if type(version) is int and version > STATE_VERSION and "sample" in stored:
        raise Hold("--state was written by a newer version of this command. Use that version or another file")
    if (version not in (1, STATE_VERSION) or set(stored) - {"version", "identity", "sample", "pauses", "watches"}
            or not all(isinstance(stored.get(key), dict) for key in ("identity", "sample"))
            or not all(isinstance(stored.get(key, {}), dict) for key in ("pauses", "watches"))):
        raise Hold("--state names a file that is not a wait baseline")
    return stored


def _older_records(pauses: dict) -> dict:
    """The read counts of a version 1 file, which kept them for each service."""
    return {watch: {"failed_reads": count, "reason": "rate_limited", "stopped": count >= READ_BUDGET}
            for pause in pauses.values() for watch, count in pause.get("counts", {}).items()}


class WaitState:
    """The records of the watches of one call. ``instance`` and ``repository`` are None when no watch needs them."""

    def __init__(self, path: Path, watches: list[str], *, instance: str | None, repository: str | None):
        stored = _stored_state(path)
        known = stored.get("identity", {})
        # A watch is compared only with the same resource. A call that names no instance or repository keeps the known one.
        same = {"workchord": instance in (None, known.get("instance")),
                "github": repository in (None, known.get("repository")), None: True}
        records = stored.get("watches") or _older_records(stored.get("pauses", {}))
        kept = [watch for watch in watches if same[service_of(watch)]]
        self.path = path
        self.identity = {"watches": sorted(watches), "instance": instance or known.get("instance"),
                         "repository": repository or known.get("repository")}
        self.sample: dict[str, Any] = {watch: stored["sample"][watch] for watch in kept if watch in stored.get("sample", {})}
        self.records: dict[str, dict] = {watch: {} for watch in watches} | {
            watch: records[watch] for watch in kept if watch in records}
        # GitHub limits the login of this host, whatever the repository is.
        self.pauses = {service: {"until": pause["until"], "refused": pause.get("refused", True)}
                       for service, pause in stored.get("pauses", {}).items() if service == "github" or same[service]}
        self.gave_reads_back = False
        self._written: str | None = None

    def may_begin_unread(self, now: float) -> bool:
        """Whether a call goes on that can read nothing at its start.

        It does when an earlier call read one of these watches or counted a failed read of it. It also does
        while a cooldown holds one of them back, because then nobody has tried to read that watch.
        """
        return bool(self.sample) or any(
            record.get("failed_reads") or self.resting(watch, now) for watch, record in self.records.items())

    def has_refusal(self) -> bool:
        return any(record.get("reason") == "rate_limited" for record in self.records.values())

    def failed_reads(self, watch: str) -> int:
        return self.records[watch].get("failed_reads", 0)

    def resting(self, watch: str, now: float) -> bool:
        """Whether the watch must not be read now: it is stopped, or its service is in a cooldown."""
        pause = self.pauses.get(service_of(watch))
        return bool(self.records[watch].get("stopped")) or pause is not None and pause["until"] > now

    def succeeded(self, watch: str, now: float) -> None:
        self.records[watch] = {"read_at": round(now), **self._times(watch, "changed_at")}

    def failed(self, watch: str, error: Exception, now: float) -> None:
        """Count a failed read. Only a refusal can stop the watch, and only from the fourth failure in a row on."""
        record, count = self.records[watch], self.failed_reads(watch) + 1
        refused = isinstance(error, ReadThrottle) and error.refused
        record.update(failed_reads=count, reason="rate_limited" if refused else "unreachable",
                      stopped=refused and count >= READ_BUDGET)
        if refused:
            self.pauses[service_of(watch)] = {"until": cooldown({"attempts": count - 1}, error, now)["until"], "refused": True}
        elif isinstance(error, ReadThrottle) and error.until and error.until > now:
            self.pauses[service_of(watch)] = {"until": math.ceil(error.until), "refused": False}

    def retry(self, watch: str) -> None:
        """Give one watch its reads back. A cooldown of its service stays."""
        self.gave_reads_back |= self.failed_reads(watch) > 0
        self.records[watch] = self._times(watch, "read_at", "changed_at")

    def _times(self, watch: str, *names: str) -> dict:
        return {name: self.records[watch][name] for name in names if name in self.records[watch]}

    def resumes(self) -> dict[str, float]:
        """When the cooldown after a refusal ends, for each service that has a watch to read then."""
        return {service: pause["until"] for service, pause in self.pauses.items() if pause["refused"] and any(
            service_of(watch) == service and not record.get("stopped") for watch, record in self.records.items())}

    def drop_ended_pauses(self, services: set, now: float) -> None:
        """Forget the cooldowns that had ended when these services were read.

        While a watch of the service is stopped, the end of its last cooldown stays for the owner to see.
        """
        for service in [name for name, pause in self.pauses.items() if name in services and pause["until"] <= now]:
            self.pauses[service]["refused"] = False
            if not self._stopped(service):
                del self.pauses[service]

    def _stopped(self, service: str) -> bool:
        return any(service_of(watch) == service and record.get("stopped") for watch, record in self.records.items())

    def schedule(self, tick: float) -> None:
        """Note when each watch is read next, for whoever reads the file.

        A new call does not go by this note. It reads at once whatever is neither stopped nor in a cooldown.
        """
        for watch, record in self.records.items():
            pause = self.pauses.get(service_of(watch))
            until = pause["until"] if pause else 0
            record["next_read_at"] = None if record.get("stopped") else round(
                until if pause and pause["refused"] else max(tick, until))

    def paused(self) -> dict:
        """The cooldowns of the services that this call watches. One of another service only stays in the file."""
        watched = {service_of(watch) for watch in self.records}
        return {service: {"recheck_at": pause["until"], "needs_review": self._stopped(service)}
                for service, pause in self.pauses.items() if service in watched}

    def _trouble(self) -> dict[str, str]:
        """The watches that have used up their reads, each with what that means."""
        return {watch: "stopped" if record.get("stopped") else "unreachable" for watch, record in self.records.items()
                if self.failed_reads(watch) >= READ_BUDGET}

    def owner_is_due(self) -> bool:
        """Whether the owner has not been told yet what is wrong with a watch."""
        return any(self.records[watch].get("told") != what for watch, what in self._trouble().items())

    def needs_owner(self) -> list[dict]:
        return [{"watch": watch, "reason": self.records[watch]["reason"], "failed_reads": self.failed_reads(watch),
                 "last_read_at": self.records[watch].get("read_at"), "still_read": what != "stopped",
                 "next_owner": "operator", "next_step": NEXT_STEPS[what].format(watch=watch)}
                for watch, what in self._trouble().items()]

    def reported(self, values: dict, now: float) -> None:
        """Take over what was just printed. A wait that ends before this reports the same again."""
        for watch, value in values.items():
            if self.sample[watch] != value:
                self.sample[watch], self.records[watch]["changed_at"] = value, round(now)
        for watch, what in self._trouble().items():
            self.records[watch]["told"] = what

    def save(self) -> None:
        data = {"version": STATE_VERSION, "identity": self.identity, "sample": self.sample, "watches": self.records}
        if self.pauses:
            data["pauses"] = self.pauses
        text = json.dumps(data, sort_keys=True)
        if text != self._written:
            write_json_atomic(self.path, data)
            self._written = text
