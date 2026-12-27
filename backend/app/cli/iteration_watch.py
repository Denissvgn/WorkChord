"""Read WorkChord state and wait for it to change.

``api`` makes one bounded GET with a profile credential and prints a compact
selection. ``wait`` blocks until a watched task, iteration, pull request,
supplier quota, process or file changes, then prints only what changed. It
also ends for a watch that needs its owner. Neither command changes WorkChord,
Git or GitHub, and what ``wait`` prints is a reason to read again, never a
decision.
"""

from __future__ import annotations

from contextlib import ExitStack
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time
from typing import Any
from urllib.parse import urlencode

from app.cli.iteration_ci import Hold
from app.cli.iteration_profiles import ProfileError, _get_json, _read
from app.cli.iteration_throttle import github_throttle
from app.cli.iteration_wait_state import WaitState, service_of


TASK_FIELDS = ("status", "displayed_state", "is_implemented", "is_accepted", "agent_working", "blocked_reason")
PR_FIELDS = "state,isDraft,headRefOid,reviewDecision,statusCheckRollup"
PASSING = {"SUCCESS", "NEUTRAL", "SKIPPED"}
MAX_INTERVAL = 120.0
LOCAL_INTERVAL = 1.0
READ_ERRORS = (ProfileError, OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, AttributeError)
AGENT_HEADER, ADMIN_HEADER = "X-Agent-API-Key", "X-Admin-API-Key"


def add_arguments(commands) -> None:
    from app.cli.reviewer_preflight import IDENTITIES
    reviewer = commands.add_parser("reviewer-check", help="Check review feasibility before selection and handoff")
    reviewer.add_argument("--instance-profile", type=Path, required=True)
    for name in ("task_id", *IDENTITIES):
        reviewer.add_argument("--" + name.replace("_", "-"), type=int, required=True)
    reviewer.add_argument("--assessment-id", type=int)
    reviewer.add_argument("--confirm", help="Require the same fingerprint as at selection")

    api = commands.add_parser("api", help="Read one WorkChord resource and print a compact selection")
    _add_reader_arguments(api, required=True)
    api.add_argument("path", help="Resource path below /api, for example /iterations/2/tasks")
    api.add_argument("--fields", help="Comma-separated fields to keep; dots select nested values")
    api.add_argument("--where", action="append", default=[], metavar="FIELD=VALUE",
                     help="Keep rows whose field equals the value (repeatable)")
    api.add_argument("--limit", type=int, help="Print at most this many rows")

    wait = commands.add_parser("wait", help="Block until a watched resource changes, then print the change")
    _add_reader_arguments(wait, required=False)
    wait.add_argument("--state", type=Path, required=True,
                      help="Baseline file kept between calls so a change between two waits is still reported")
    wait.add_argument("--task", type=int, action="append", default=[], help="Task ID (repeatable)")
    wait.add_argument("--iteration", type=int, action="append", default=[], help="Iteration ID (repeatable)")
    wait.add_argument("--pr", type=int, action="append", default=[], help="Pull request number (repeatable)")
    wait.add_argument("--repository", help="owner/name for --pr")
    wait.add_argument("--quota", action="append", default=[], metavar="ACTOR[:MODEL]",
                      help="Recorded supplier quota of an actor, for its default model or the named catalog key (repeatable)")
    wait.add_argument("--pid", type=int, action="append", default=[], help="Process ID (repeatable)")
    wait.add_argument("--file", type=Path, action="append", default=[],
                      help="Result file whose appearance or rewrite ends the wait (repeatable)")
    wait.add_argument("--retry", action="append", default=[], metavar="WATCH",
                      help="Read a watch again that was stopped, for example pr:7 (repeatable). Add it to one call only")
    wait.add_argument("--timeout", type=float, default=1500, help="Seconds to wait before reporting no change")
    wait.add_argument("--interval", type=float, default=30, help="First polling interval in seconds; it backs off")


def _add_reader_arguments(command, *, required: bool) -> None:
    command.add_argument("--instance-profile", type=Path, required=required)
    command.add_argument("--secret-ref", help="Profile credential name; defaults to the dispatch reader")


def _reader(args, http_get):
    """Return a GET bound to the profile origin and credential, the origin, and the credential variable names.

    The dispatch reader is an operator credential; every other reference is an agent credential.
    """
    instance = _read(args.instance_profile.resolve())
    refs = instance.get("secret_refs")
    dispatch = instance.get("dispatch")
    reader_ref = dispatch.get("reader_secret_ref") if isinstance(dispatch, dict) else None
    ref = args.secret_ref or reader_ref
    name = refs.get(ref) if isinstance(refs, dict) and isinstance(ref, str) else None
    key = os.environ.get(name, "") if isinstance(name, str) else ""
    if not key:
        raise Hold("read_credential_unavailable")
    origin = instance.get("base_url")
    header = ADMIN_HEADER if ref == reader_ref else AGENT_HEADER
    names = {value for value in refs.values() if isinstance(value, str)}
    return (lambda path: http_get(origin, path, key, header=header)), origin, names


def _pick(value: Any, field: str) -> Any:
    for part in field.split("."):
        value = value.get(part) if isinstance(value, dict) else None
    return value


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value)


def _emit(value: Any) -> None:
    print(json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True), flush=True)


def reviewer_check(args, *, http_get=_get_json):
    """Use only the configured project PM reader, never the dispatch administrator."""
    from app.cli.reviewer_preflight import FEATURE, IDENTITIES, check_reviewer

    instance = _read(args.instance_profile.resolve())
    pm = instance.get("routing_reader") or {}
    origin = instance.get("base_url")
    ref = pm.get("secret_ref")
    if not ref or not origin or pm.get("base_url", origin) != origin:
        raise Hold("pm_reader_unavailable")
    name = instance.get("secret_refs", {}).get(ref)
    key = os.environ.get(name or "")
    if not key or ref == (instance.get("dispatch") or {}).get("reader_secret_ref"):
        raise Hold("pm_reader_unavailable")
    try:
        capabilities = http_get(origin, "/agent/capabilities", key, header=AGENT_HEADER)
        if (not isinstance(capabilities, dict) or FEATURE not in (capabilities.get("features") or [])
                or not isinstance(capabilities.get("actor"), dict) or capabilities["actor"].get("role") != "pm"
                or "planning:read" not in (capabilities.get("scopes") or []) or capabilities.get("access_notice")):
            raise Hold("reviewer_feasibility_unavailable")
        result = check_reviewer(lambda path: http_get(origin, path, key, header=AGENT_HEADER),
                                args.task_id, **{k: getattr(args, k) for k in IDENTITIES},
                                assessment_id=args.assessment_id, confirm=args.confirm)
    except ProfileError as exc:
        raise Hold("reviewer_feasibility_unavailable") from exc
    _emit(result)
    return 0 if result["status"] == "eligible" else 2


def api(args, *, http_get=_get_json) -> int:
    if not re.fullmatch(r"/[A-Za-z0-9_\-./?=&%,:]*", args.path) or ".." in args.path or "//" in args.path:
        raise Hold("Resource path must be a plain path below /api")
    conditions = [item.partition("=") for item in args.where]
    if any(not field or not separator for field, separator, _ in conditions):
        raise Hold("Write each --where as FIELD=VALUE")
    fields = [field for field in (args.fields or "").split(",") if field]
    read, _, _ = _reader(args, http_get)
    try:
        value = read(args.path)
    except ProfileError as exc:
        raise Hold(str(exc)) from None

    def shape(row):
        return {field: _pick(row, field) for field in fields} if fields and isinstance(row, dict) else row

    rows = value.get("items") if isinstance(value, dict) and isinstance(value.get("items"), list) else value
    if not isinstance(rows, list):
        _emit(shape(value))
        return 0
    kept = [row for row in rows if all(_text(_pick(row, field)) == wanted for field, _, wanted in conditions)]
    _emit({"count": len(kept), "rows": [shape(row) for row in kept[:args.limit]]})
    return 0


def _task(row: dict, now: float) -> dict:
    evidence = row.get("delivery_evidence") or {}
    review, merge = evidence.get("review"), evidence.get("merge")
    gates, claim_end = row.get("owner_approval_wait"), row.get("claim_expires_at")
    return {
        **{field: row.get(field) for field in TASK_FIELDS},
        "approval": gates and {"missing": gates["total"], "tasks": [gate["task_id"] for gate in gates["gates"]]},
        # The claim has a value of its own. Its code here would report the same change a second time.
        "blockers": sorted(set((row.get("agent_readiness") or {}).get("blocker_codes") or ()) - {"claim"}),
        "awaiting_merge": bool(row.get("accepted_awaiting_merge")),
        "review": review and {"state": review["state"], "assignment_id": review.get("assignment_id")},
        "merge": merge and merge["state"],
        "claim": claim_end and ("live" if datetime.fromisoformat(claim_end).timestamp() > now else "lapsed"),
    }


def _task_tree(rows: list, now: float) -> dict:
    """Flatten an iteration's root tasks and every nested child into one map by task ID."""
    tasks, pending = {}, list(rows)
    while pending:
        row = pending.pop()
        tasks[str(row["id"])] = _task(row, now)
        pending.extend(row.get("children") or [])
    return tasks


def _quota(data: dict, actor: int, model: str | None) -> dict:
    """What WorkChord has recorded for one actor and model, without amounts. WorkChord judges it, not this host."""
    row, = data["agents"]
    if row["actor_id"] != actor or model and row["catalog_key"] != model:
        raise ValueError("The answer is about another actor or model")
    seen = row["observation"]
    return {"account_id": row["account_id"], "account_kind": row["account_kind"], "model": row["catalog_key"],
            **{field: seen[field] for field in ("state", "reason", "next_action")}}


def _checks(rollup: Any) -> str:
    """Reduce a check rollup to one state so a wait ends on an outcome, not on each finished job."""
    states = set()
    for check in rollup or []:
        if check.get("__typename") == "StatusContext":
            state = check.get("state")
            states.add("pending" if state in {"PENDING", "EXPECTED"} else "passed" if state == "SUCCESS" else "failed")
        elif check.get("status") != "COMPLETED":
            states.add("pending")
        else:
            states.add("passed" if check.get("conclusion") in PASSING else "failed")
    return next((state for state in ("failed", "pending", "passed") if state in states), "none")


def _pull_request(number: int, repository: str, run, env: dict) -> dict:
    try:
        output = run(["gh", "pr", "view", str(number), "--repo", f"github.com/{repository}", "--json", PR_FIELDS],
                     check=True, capture_output=True, text=True, timeout=60, env=env).stdout
    except subprocess.CalledProcessError as exc:
        throttle = github_throttle(exc.stderr or "")
        if throttle:
            raise throttle from None
        raise
    pr = json.loads(output)
    return {"state": pr["state"], "draft": pr["isDraft"], "head": pr["headRefOid"],
            "review": pr.get("reviewDecision") or None, "checks": _checks(pr.get("statusCheckRollup"))}


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass  # The process exists under another user.
    return True


def _file(path: Path) -> dict | None:
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return {"size": info.st_size, "mtime_ns": info.st_mtime_ns}


def _quota_watch(item: str, read):
    actor, _, model = item.partition(":")
    if not re.fullmatch(r"[1-9][0-9]{0,9}", actor) or item.endswith(":"):
        raise Hold("Write --quota as ACTOR or ACTOR:MODEL")
    path = "/supplier-capacity?" + urlencode({"actor_id": actor, **({"catalog_key": model} if model else {})})
    return lambda: _quota(read(path), int(actor), model or None)


def _watches(args, read, run, env, pid_alive, wall) -> dict:
    """Map each watch name to a function returning its current comparable value."""
    watches = {}
    for task_id in args.task:
        watches[f"task:{task_id}"] = lambda task_id=task_id: _task(read(f"/tasks/{task_id}"), wall())
    for iteration_id in args.iteration:
        watches[f"iteration:{iteration_id}"] = lambda iteration_id=iteration_id: _task_tree(
            read(f"/iterations/{iteration_id}/tasks"), wall())
    for item in args.quota:
        watches[f"quota:{item}"] = _quota_watch(item, read)
    for number in args.pr:
        watches[f"pr:{number}"] = lambda number=number: _pull_request(number, args.repository, run, env)
    for pid in args.pid:
        watches[f"pid:{pid}"] = lambda pid=pid: "running" if pid_alive(pid) else "exited"
    for path in args.file:
        watches[f"file:{path}"] = lambda path=path: _file(path)
    return watches


def _delta(before: Any, after: Any) -> tuple[Any, Any]:
    if isinstance(before, dict) and isinstance(after, dict):
        changed = [key for key in sorted(set(before) | set(after)) if before.get(key) != after.get(key)]
        return {key: before.get(key) for key in changed}, {key: after.get(key) for key in changed}
    return before, after


def _add_new_fields(sample: dict, current: dict) -> None:
    """Take over the task fields that a baseline of an older version lacks. That is no change of the task."""
    for name in set(sample) & set(current):
        was, now = sample[name], current[name]
        if name.startswith("task:"):
            was, now = {name: was}, {name: now}
        elif not name.startswith("iteration:"):
            continue
        for task in set(was) & set(now):
            was[task].update({field: value for field, value in now[task].items() if field not in was[task]})


def _events(before: dict, after: dict) -> list[dict]:
    events = []
    for name, now in after.items():
        if name not in before or before[name] == now:
            continue  # A watch seen for the first time sets its baseline.
        was = before[name]
        if name.startswith("iteration:"):
            for task_id in sorted(set(was) | set(now), key=int):
                if was.get(task_id) != now.get(task_id):
                    old, new = _delta(was.get(task_id), now.get(task_id))
                    events.append({"watch": f"{name}/task:{task_id}", "before": old, "after": new})
        else:
            # A quota is named whole: what its state says depends on the account and the model it is about.
            old, new = (was, now) if name.startswith("quota:") else _delta(was, now)
            events.append({"watch": name, "before": old, "after": new})
    return events


def _check_request(args) -> None:
    if not (args.task or args.iteration or args.quota or args.pr or args.pid or args.file):
        raise Hold("Name at least one task, iteration, quota, pull request, process or file to watch")
    if args.pr and not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository or ""):
        raise Hold("Supply --repository owner/name with --pr")
    if not 0 < args.timeout <= 86400 or args.interval < 1:
        raise Hold("Use a timeout of at most one day and an interval of at least one second")
    if (args.task or args.iteration or args.quota) and args.instance_profile is None:
        raise Hold("Supply --instance-profile to watch a task, an iteration or a quota")


def _only_wait(path: Path):
    """The lock of a state file. It ends with the process that holds it."""
    from app.cli.iteration_publish import _journal_lock

    lock = _journal_lock(path)
    try:
        lock.__enter__()
    except Hold:
        raise Hold("Another wait uses this state file, or its lock file cannot be used. Nothing was read") from None
    return lock


def wait(args, *, http_get=_get_json, run=subprocess.run, clock=time.monotonic, sleep=time.sleep,
         pid_alive=_pid_alive, wall=time.time) -> int:
    _check_request(args)
    read, origin, secret_names = None, None, set()
    if args.task or args.iteration or args.quota:
        read, origin, secret_names = _reader(args, http_get)
    env = {name: value for name, value in os.environ.items() if name not in secret_names}
    watches = _watches(args, read, run, env, pid_alive, wall)
    if unknown := sorted(set(args.retry) - set(watches)):
        raise Hold(f"--retry names a watch that this call does not watch: {', '.join(unknown)}")
    with ExitStack() as resources:
        resources.push(_only_wait(args.state))
        state = WaitState(args.state, list(watches), instance=origin, repository=args.repository if args.pr else None)
        for name in args.retry:
            state.retry(name)
        return _WaitLoop(watches, state, clock, sleep, wall).run(args.timeout, args.interval)


class _WaitLoop:
    """One call: read what is due, end for news or at the timeout, otherwise sleep until something is due.

    The timer and the timeout follow the monotonic clock. A cooldown follows the wall clock, because it
    outlives the process.
    """

    def __init__(self, watches: dict, state: WaitState, clock, sleep, wall):
        self.watches, self.state = watches, state
        self.clock, self.sleep, self.wall = clock, sleep, wall
        self.on_host = [name for name in watches if service_of(name) is None]
        self.unread: set[str] = set()

    def run(self, timeout: float, interval: float) -> int:
        started, delay = self.clock(), interval
        self.end = started + timeout
        self.tick = started
        # Asked before the first read. A time that this read itself brings with HTTP 503 does not count.
        known, due = self.state.may_begin_unread(self.wall()), set(self.watches)
        while True:
            current = self._read_due(due)
            if not (known or current or self.state.has_refusal()):
                if self.state.gave_reads_back:
                    self.state.save()  # Otherwise the next call would find the watch stopped again.
                raise Hold("Nothing watched could be read; check the profile, credential and host access")
            known = True
            if self.clock() >= self.tick:
                self.tick, delay = self.clock() + delay, min(delay * 1.5, MAX_INTERVAL)
            events = self._find_changes(current)
            if events or self.state.owner_is_due() or self.clock() >= self.end:
                self._print_result(events, current, round(self.clock() - started))
                return 0
            due = self._sleep_until_due()

    def _read_due(self, due: set[str]) -> dict:
        """Read the due watches. One that keeps failing comes last: its refusal would hold back the others."""
        current, began = {}, self.wall()
        for name in sorted((name for name in self.watches if name in due), key=self.state.failed_reads):
            if self.state.resting(name, self.wall()):
                self.unread.add(name)
                continue
            try:
                current[name] = self.watches[name]()
            except READ_ERRORS as exc:
                self.state.failed(name, exc, self.wall())
                self.unread.add(name)
            else:
                self.state.succeeded(name, self.wall())
                self.unread.discard(name)
        self.state.drop_ended_pauses({service_of(name) for name in due}, began)
        return current

    def _find_changes(self, current: dict) -> list[dict]:
        """The changes. Everything else is saved now, a change only after it was printed."""
        sample = self.state.sample
        _add_new_fields(sample, current)
        for name, value in current.items():
            sample.setdefault(name, value)
        self.state.schedule(self.wall() + self.tick - self.clock())
        self.state.save()
        return _events(sample, current)

    def _print_result(self, events: list[dict], current: dict, waited: int) -> None:
        result = {"changed": bool(events), "waited_s": waited, "unavailable": [
            name for name in self.watches if name in self.unread]}
        if paused := self.state.paused():
            result["paused"] = paused
        if needs_owner := self.state.needs_owner():
            result["needs_owner"] = needs_owner
        _emit({**result, "events": events} if events else {**result, "watching": sorted(self.watches)})
        self.state.reported(current, self.wall())
        self.state.save()

    def _due_now(self) -> set[str]:
        """All watches at the timer and at the end, and those of a service whose cooldown after a refusal has ended."""
        if self.clock() >= min(self.tick, self.end):
            return set(self.watches)
        ended = {service for service, until in self.state.resumes().items() if until <= self.wall()}
        return {name for name in self.watches if service_of(name) in ended}

    def _sleep_until_due(self) -> set[str]:
        """Sleep, and look at the processes and files of this host every second."""
        while not (due := self._due_now()):
            left = min(self.tick - self.clock(), self.end - self.clock(),
                       *(until - self.wall() for until in self.state.resumes().values()))
            # Real clocks run on while this is worked out, so nothing may be left of a very short time.
            self.sleep(max(0.0, min(LOCAL_INTERVAL, left) if self.on_host else left))
            if changed := {name for name in self.on_host if self._differs(name)}:
                return changed | self._due_now()
        return due

    def _differs(self, name: str) -> bool:
        try:
            return name in self.state.sample and self.watches[name]() != self.state.sample[name]
        except READ_ERRORS:
            return False  # The next read at the timer counts the failure.
