"""Bounded read backoff, scoped to one service in a watch journal."""
from __future__ import annotations

from email.utils import parsedate_to_datetime
import math
import re
import time

from app.cli.iteration_profiles import ProfileError


class ReadThrottle(ProfileError):
    """Only delay data leaves the adapter. Never persist headers or response bodies.

    ``refused`` is False when the service named a time without refusing the rate, as with HTTP 503.
    """

    def __init__(self, until: float | None = None, *, refused: bool = True):
        super().__init__("Temporarily rate limited")
        self.until, self.refused = until, refused


def retry_deadline(headers, now: float) -> float | None:
    values = {k.lower(): str(v).strip() for k, v in headers.items()}
    retry = values.get("retry-after", "")
    deadlines = []
    if re.fullmatch(r"[0-9]{1,10}", retry):
        deadlines.append(now + int(retry))
    elif retry:
        try:
            date = parsedate_to_datetime(retry)
            if date.tzinfo:
                deadlines.append(date.timestamp())
        except (ValueError, TypeError, OverflowError):
            pass
    reset = values.get("x-ratelimit-reset", "")
    if values.get("x-ratelimit-remaining") == "0" and re.fullmatch(r"[0-9]{1,12}", reset):
        deadlines.append(int(reset))
    return max((stamp for stamp in deadlines if stamp > now), default=None)


def github_throttle(stderr: str) -> ReadThrottle | None:
    if not re.search(r"(?i)(?:HTTP 429\b|\brate limit exceeded\b|\bsecondary rate limit\b)", stderr):
        return None
    headers = dict(re.findall(r"(?im)^(retry-after|x-ratelimit-(?:remaining|reset)):\s*([^\r\n]+)", stderr))
    return ReadThrottle(retry_deadline(headers, time.time()))


def cooldown(previous: dict, error: ReadThrottle, now: float) -> dict:
    attempts = previous.get("attempts", 0) + 1
    # Three probes after the initial refusal, then stop until operator reconciliation.
    wait = 60 * 2 ** min(attempts - 1, 3)
    until = error.until if error.until and error.until > now else now + wait
    return {"until": math.ceil(until), "attempts": attempts}
