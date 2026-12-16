"""Read-only adapters for observations supplied by subscription runtimes.

The input comes from a host-owned status stream, never an agent prompt. Keep
only normalized window values. No provider settings or credits are changed.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
import sys

from app.cli.iteration_ci import Hold, load_json, write_json_atomic
from app.cli.iteration_limits import Sample, instant, now_utc


def _percent(value, *, fraction=False) -> str:
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise Hold("Missing or invalid supplier percentage") from None
    if not amount.is_finite() or not 0 <= amount <= (1 if fraction else 100):
        raise Hold("Supplier percentage out of bounds")
    if fraction:
        amount = (1 - amount) * 100
    # Match the ledger's six decimal places, preserving fractional readings.
    return format(amount, ".6f")


def _reset(value, observed, duration):
    if type(value) is int:
        value = datetime.fromtimestamp(value, timezone.utc)
    elif isinstance(value, str):
        value = instant(value)
    else:
        raise Hold("Missing provider reset time")
    if not observed < value <= observed + duration + timedelta(minutes=1):
        raise Hold("Stale or inconsistent provider reset time")
    return value


def _claude(packet, observed, mapping):
    limits = packet.get("rate_limits") or {}
    if set(limits) - {"five_hour", "seven_day"} or set(mapping) != {"seven_day"}:
        raise Hold("Check Claude Code quota coverage before dispatch")
    weekly = limits.get("seven_day") or {}
    row = (_percent(weekly.get("used_percentage")),
           _reset(weekly.get("resets_at"), observed, timedelta(days=7)))
    stop = None
    short = limits.get("five_hour")
    if short is not None:
        end = _reset(short.get("resets_at"), observed, timedelta(hours=5))
        if Decimal(_percent(short.get("used_percentage"))) == 100:
            stop = end
    return {mapping["seven_day"]: row}, stop


def _antigravity(packet, observed, mapping):
    command = packet.get("command", {})
    if (packet.get("status") != "SUCCESS" or command.get("name") != "usage"
            or packet.get("num_turns", 0) != 0):
        raise Hold("Expected Antigravity usage command data")
    windows, stops = {}, []
    for group in command["data"]["groups"]:
        # Catalog bindings select groups by stable bucket ID, never by display name or order.
        rows = group["buckets"]
        selected = [r for r in rows if r["id"] in mapping]
        if not selected:
            continue
        if len(selected) != 1 or selected[0]["window"] != "weekly":
            raise Hold("Ambiguous Antigravity weekly bucket")
        key = mapping[selected[0]["id"]]
        if key in windows or sum(r["window"] == "weekly" for r in rows) != 1:
            raise Hold("Duplicate Antigravity window")
        for r in rows:
            used = _percent(r.get("remaining_fraction"), fraction=True)
            if r["window"] == "weekly":
                windows[key] = (used, _reset(r.get("reset_time"), observed, timedelta(days=7)))
            elif r["window"] == "5h":
                if "reset_time" in r or Decimal(used) == 100:
                    end = _reset(r.get("reset_time"), observed, timedelta(hours=5))
                    if Decimal(used) == 100:
                        stops.append(end)
            else:
                raise Hold("Unrecognized Antigravity limit")
    return windows, max(stops, default=None)


def _windows(packet, observed, mapping):
    """Portable host observations use WorkChord window keys and absolute times."""
    rows = {}
    for item in packet["windows"]:
        name = item["key"]
        if name not in mapping or mapping[name] in rows:
            raise Hold("Check reported subscription window keys")
        rows[mapping[name]] = (_percent(item["used_percent"]),
                               _reset(item["resets_at"], observed, timedelta(days=7)))
    stop = packet.get("session_limited_until")
    return rows, _reset(stop, observed, timedelta(days=7)) if stop is not None else None


def normalize(harness, data, observed, mapping, *, portable=False):
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,39}", harness):
        raise Hold("Invalid harness name")
    if not mapping or len(mapping) > 10 or len(mapping) != len(set(mapping.values())) or any(
            not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,59}", k) for k in mapping.values()):
        raise Hold("Invalid or duplicate subscription window mapping")
    if portable:
        if not data.get("observed_at"):
            raise Hold("Missing provider observation time")
        if data.get("harness") != harness:
            raise Hold("Observation is from another harness")
        if data.get("observed_at"):
            stamp = instant(data["observed_at"])
            if not observed - timedelta(minutes=10) <= stamp <= observed:
                raise Hold("Stale or future observation")
            observed = stamp
        rows, stop = _windows(data, observed, mapping)
    elif harness == "claude-code":
        rows, stop = _claude(data, observed, mapping)
    elif harness == "antigravity":
        rows, stop = _antigravity(data, observed, mapping)
    else:
        raise Hold("Use the portable measurement format for this harness")
    if set(rows) != set(mapping.values()):
        raise Hold("Missing subscription windows")
    return Sample(observed, rows, stop, harness)


def _binding(args):
    if min(args.actor_id, args.account_id) <= 0:
        raise Hold("Check subscription identity")
    from app.cli.iteration_profiles import _read, _service_origin

    origin = _read(args.instance_profile.resolve())["base_url"]
    if not _service_origin(origin):
        raise Hold("Check the WorkChord origin")
    return {"account": args.account_id, "actor": args.actor_id, "harness": args.harness, "instance": origin.rstrip("/")}


def _mapping(args):
    if args.window:
        values = dict(item.split("=", 1) for item in args.window)
        if len(values) != len(args.window):
            raise Hold("Duplicate source bucket")
        return values
    if args.harness == "antigravity" and not args.portable:
        raise Hold("Map each applicable Antigravity weekly group to its WorkChord window")
    name = "seven_day" if args.harness == "claude-code" and not args.portable else "weekly"
    return {name: "weekly"}


def capture(args):
    """Accept a live pipe. Never store the full status line, conversation or session identifiers."""
    from app.cli.iteration_publish import _journal_lock

    raw = sys.stdin.buffer.read(1_000_001)
    if len(raw) > 1_000_000:
        raise Hold("Oversize status event")
    binding = _binding(args)
    mapping = _mapping(args)
    event = json.loads(raw)
    received = now_utc()
    if args.portable:
        observed = received  # The portable adapter requires the event's own timestamp.
    else:
        if not args.observed_at:
            raise Hold("Preserve the original runtime observation time with --observed-at")
        observed = instant(args.observed_at)
        if not received - timedelta(minutes=10) <= observed <= received:
            raise Hold("Stale or future runtime event")
    reading = normalize(args.harness, event, observed, mapping, portable=args.portable)
    # A status display can repaint the same event. Only allow new evidence. Include
    # the source timestamp for portable events, never the local pipe arrival time.
    evidence = reading.payload()
    if not args.portable:
        evidence.pop("observed_at")
        if args.harness == "claude-code":
            short = event["rate_limits"].get("five_hour") or {}
            evidence["short"] = [short.get("used_percentage"), short.get("resets_at")]
        elif args.harness == "antigravity":
            evidence["short"] = sorted((row["id"], row.get("remaining_fraction"), row.get("reset_time"))
                                       for group in event["command"]["data"]["groups"]
                                       if any(b["id"] in mapping for b in group["buckets"])
                                       for row in group["buckets"] if row["window"] == "5h")
    fingerprint = hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()
    with _journal_lock(args.readings):
        old = load_json(args.readings) if args.readings.exists() else None
        if old is not None and (old.get("binding") != binding or old.get("mapping") != mapping):
            raise Hold("Use a separate capture file for each subscription profile")
        previous = old["samples"][-1:] if old else []
        history = old["fingerprints"] if old else []
        if fingerprint in history:
            raise Hold("Duplicate supplier observation")
        if previous and instant(previous[0]["observed_at"]) >= reading.observed:
            raise Hold("A newer or duplicate observation already exists")
        write_json_atomic(args.readings, {"binding": binding, "mapping": mapping,
                                         "samples": previous + [reading.payload()],
                                         "fingerprints": history[-1:] + [fingerprint]})
    return 0


def captured_reader(path: Path, actor: int, account: int, harness: str, *, instance: str, clock=now_utc):
    """Use the newest reading. Supply a distinct confirmation only for the same reset."""
    data = load_json(path)
    if not instance or data["binding"] != {"account": account, "actor": actor, "harness": harness, "instance": instance}:
        raise Hold("Observation does not belong to this subscription profile")
    keys = {key: key for key in data["mapping"].values()}
    if not 1 <= len(data["samples"]) <= 2 or not all(item.get("observed_at") for item in data["samples"]):
        raise Hold("Missing subscription capture time")
    last = data["samples"][-1]
    latest = normalize(harness, last, clock(), keys, portable=True)
    confirmed = False
    if len(data["samples"]) == 2 and len(set(data["fingerprints"])) == 2:
        try:
            earlier = normalize(harness, data["samples"][0], clock(), keys, portable=True)
            confirmed = (earlier.observed < latest.observed and earlier.short_stop == latest.short_stop
                         and all(earlier.windows[k][1] == end and Decimal(earlier.windows[k][0]) <= Decimal(used)
                                 for k, (used, end) in latest.windows.items()))
        except Hold:
            pass  # The latest reading alone is still sufficient inside a known window.
    return latest, confirmed


def add_arguments(commands):
    capture_parser = commands.add_parser("quota-capture", help="Read one live subscription status event from stdin")
    capture_parser.add_argument("--instance-profile", required=True, type=Path)
    capture_parser.add_argument("--actor-id", required=True, type=int)
    capture_parser.add_argument("--account-id", required=True, type=int)
    capture_parser.add_argument("--harness", required=True)
    capture_parser.add_argument("--readings", required=True, type=Path)
    capture_parser.add_argument("--observed-at", help="Original ISO timestamp of the native status event")
    capture_parser.add_argument("--window", action="append", metavar="SOURCE=WINDOW")
    capture_parser.add_argument("--portable", action="store_true", help="Read WorkChord measurement JSON")
