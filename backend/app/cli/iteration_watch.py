"""Read WorkChord state and wait for it to change.

``api`` makes one bounded GET with a profile credential and prints a compact
selection. ``wait`` blocks until a watched task, iteration, pull request,
process or file changes, then prints only what changed. Neither command
changes WorkChord, Git or GitHub.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import time
from typing import Any

from app.cli.iteration_ci import Hold, load_json, write_json_atomic
from app.cli.iteration_profiles import ProfileError, _get_json, _read
from app.cli.iteration_throttle import ReadThrottle, cooldown, github_throttle


TASK_FIELDS = ("status", "displayed_state", "is_implemented", "is_accepted", "agent_working", "blocked_reason")
PR_FIELDS = "state,isDraft,headRefOid,reviewDecision,statusCheckRollup"
PASSING = {"SUCCESS", "NEUTRAL", "SKIPPED"}
MAX_INTERVAL = 120.0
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
    wait.add_argument("--pid", type=int, action="append", default=[], help="Process ID (repeatable)")
    wait.add_argument("--file", type=Path, action="append", default=[],
                      help="Result file whose appearance or rewrite ends the wait (repeatable)")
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
    print(json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True))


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


def _task(row: dict) -> dict:
    return {field: row.get(field) for field in TASK_FIELDS}


def _task_tree(rows: list) -> dict:
    """Flatten an iteration's root tasks and every nested child into one map by task ID."""
    tasks, pending = {}, list(rows)
    while pending:
        row = pending.pop()
        tasks[str(row["id"])] = _task(row)
        pending.extend(row.get("children") or [])
    return tasks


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


def _watches(args, read, run, env, pid_alive) -> dict:
    """Map each watch name to a function returning its current comparable value."""
    watches = {}
    for task_id in args.task:
        watches[f"task:{task_id}"] = lambda task_id=task_id: _task(read(f"/tasks/{task_id}"))
    for iteration_id in args.iteration:
        watches[f"iteration:{iteration_id}"] = lambda iteration_id=iteration_id: _task_tree(
            read(f"/iterations/{iteration_id}/tasks"))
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
            old, new = _delta(was, now)
            events.append({"watch": name, "before": old, "after": new})
    return events


def wait(args, *, http_get=_get_json, run=subprocess.run, clock=time.monotonic, sleep=time.sleep,
         pid_alive=_pid_alive, wall=time.time) -> int:
    if not (args.task or args.iteration or args.pr or args.pid or args.file):
        raise Hold("Name at least one task, iteration, pull request, process or file to watch")
    if args.pr and not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository or ""):
        raise Hold("Supply --repository owner/name with --pr")
    if not 0 < args.timeout <= 86400 or args.interval < 1:
        raise Hold("Use a timeout of at most one day and an interval of at least one second")
    read, origin, secret_names = None, None, set()
    if args.task or args.iteration:
        if args.instance_profile is None:
            raise Hold("Supply --instance-profile to watch a task or iteration")
        read, origin, secret_names = _reader(args, http_get)
    env = {name: value for name, value in os.environ.items() if name not in secret_names}
    watches = _watches(args, read, run, env, pid_alive)

    # The same watch names on another instance or repository are different resources.
    identity = {"watches": sorted(watches), "instance": origin, "repository": args.repository if args.pr else None}
    baseline, pauses = {}, {}
    if args.state.exists():
        stored = load_json(args.state)
        if (set(stored) - {"identity", "sample", "pauses"} or not isinstance(stored.get("identity"), dict)
                or not isinstance(stored.get("pauses", {}), dict)
                or not isinstance(stored.get("sample"), dict)):
            raise Hold("--state names a file that is not a wait baseline")  # Never overwrite another file.
        if stored["identity"] == identity:
            baseline = stored["sample"]
            pauses = stored.get("pauses", {})
    persisted = dict(pauses)
    started, delay = clock(), args.interval
    while True:
        current, unavailable = {}, []
        for name, sample in watches.items():
            service = "github" if name.startswith("pr:") else "workchord" if name.startswith(("task:", "iteration:")) else None
            previous = pauses.get(service, {})
            if previous and (previous["attempts"] > 3 or previous["until"] > wall()):
                unavailable.append(name)
                continue
            try:
                current[name] = sample()
                counts = dict(previous.get("counts", {}))
                if counts.pop(name, None) is not None:
                    if counts:
                        pauses[service] = {**previous, "attempts": max(counts.values()), "counts": counts}
                    else:
                        pauses.pop(service, None)
            except ReadThrottle as exc:
                if service is None:
                    raise
                # A service cooldown gates all siblings, but only a successful read of the
                # same resource resets that resource's retry budget.
                counts = dict(previous.get("counts", {}))
                retry = cooldown({"attempts": counts.get(name, 0)}, exc, wall())
                counts[name] = retry["attempts"]
                pauses[service] = {**retry, "counts": counts, "attempts": max(counts.values())}
                unavailable.append(name)
            except (ProfileError, OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, AttributeError):
                unavailable.append(name)  # Keep the baseline; an unreadable watch is not a change.
        if not current and not baseline and not pauses:
            raise Hold("Nothing watched could be read; check the profile, credential and host access")
        events = _events(baseline, current)
        if events or pauses != persisted or any(name not in baseline for name in current):
            baseline = {**baseline, **current}
            state = {"identity": identity, "sample": baseline}
            if pauses:
                state["pauses"] = pauses
            write_json_atomic(args.state, state)
            persisted = dict(pauses)
        waited = clock() - started
        if events or waited >= args.timeout or (not current and pauses):
            result = {"changed": bool(events), "waited_s": round(waited), "unavailable": unavailable}
            if pauses:
                result["paused"] = {k: {"recheck_at": v["until"], "needs_review": v["attempts"] > 3}
                                    for k, v in pauses.items()}
            _emit({**result, "events": events} if events else {**result, "watching": sorted(watches)})
            return 0
        sleep(min(delay, args.timeout - waited))
        delay = min(delay * 1.5, MAX_INTERVAL)
